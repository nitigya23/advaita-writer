"""
relevance_agent.py
------------------
Scores a list of news items for relevance to Advaita
("AI + Automation + Applied Innovation") using the DeepSeek Chat API.

Each item is scored 0-100 across four weighted dimensions:
  - AI relevance          (30 %)
  - Business relevance    (30 %)  — SMEs / education / recruitment
  - Viral potential       (20 %)
  - Audience fit          (20 %)

Output is the top 30 % of items (or top 30, whichever is fewer),
sorted by weighted score descending, each enriched with a "score"
and a one-line "reasoning" field.

Usage:
    python relevance_agent.py --run-tests [--verbose]
    python relevance_agent.py --input news.json [--verbose] [--json]

Requirements:
    pip install requests python-dotenv

Environment:
    Create a .env file in the same directory as this script:
        DEEPSEEK_API_KEY=sk-...
"""

from __future__ import annotations

import os
import sys
import json
import math
import argparse
import textwrap
from typing import TypedDict

import requests
from dotenv import load_dotenv

import db_utils

# Load .env from the same directory as this script
load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))


# ---------------------------------------------------------------------------
# Types
# ---------------------------------------------------------------------------

class NewsItem(TypedDict):
    title:   str
    summary: str
    source:  str


class ScoredItem(NewsItem):
    ai_relevance:       int
    business_relevance: int
    viral_potential:    int
    audience_fit:       int
    score:              float   # weighted average, 0-100
    reasoning:          str


# ---------------------------------------------------------------------------
# Scoring weights
# ---------------------------------------------------------------------------

WEIGHTS = {
    "ai_relevance":       0.30,
    "business_relevance": 0.30,
    "viral_potential":    0.20,
    "audience_fit":       0.20,
}


def weighted_score(raw: dict[str, int]) -> float:
    """Compute the weighted average from raw sub-scores."""
    return round(
        sum(raw[k] * w for k, w in WEIGHTS.items()),
        1,
    )


# ---------------------------------------------------------------------------
# Prompt construction
# ---------------------------------------------------------------------------

def get_system_prompt() -> str:
    try:
        memory = db_utils.get_brand_memory()
        positioning = memory.get("positioning", "AI + Automation + Applied Innovation")
        target_icp = memory.get("target_icp", "SMEs needing automation, educational institutions, recruitment/hiring sector")
    except Exception:
        positioning = "AI + Automation + Applied Innovation"
        target_icp = "SMEs needing automation, educational institutions, recruitment/hiring sector"

    return f"""\
You are a content relevance analyst for **Advaita**, a brand positioned as
"{positioning}".

Advaita creates content for core audiences:
{target_icp}

Your task: given a news item (title + summary + source), score it on four
dimensions, each from 0 to 100:

  - ai_relevance       (0-100): How directly does this involve AI, ML,
                                 automation, or related technology?
  - business_relevance (0-100): How useful/actionable is this for any of
                                 Advaita's target audiences?
  - viral_potential    (0-100): How likely is this to generate engagement,
                                 shares, or discussion on LinkedIn?
  - audience_fit       (0-100): How well does it match the mindset of
                                 forward-thinking business professionals who
                                 follow Advaita?

Scoring guidance:
  90-100 → Directly on-brand, highly timely, clear value for Advaita content.
  70-89  → Strong relevance with minor gaps.
  50-69  → Moderate relevance; useful but not ideal for Advaita's voice.
  30-49  → Tangential; could be stretched to fit but requires significant work.
  0-29   → Off-brand or irrelevant to Advaita's audiences.

Return ONLY a valid JSON object — no markdown fences, no extra text:
{{
  "ai_relevance":       <integer 0-100>,
  "business_relevance": <integer 0-100>,
  "viral_potential":    <integer 0-100>,
  "audience_fit":       <integer 0-100>,
  "reasoning":          "<one concise sentence explaining the overall score>"
}}
"""


def build_user_prompt(item: NewsItem) -> str:
    return textwrap.dedent(f"""\
        Score this news item for Advaita content relevance.

        Title:   {item['title']}
        Summary: {item['summary']}
        Source:  {item['source']}
    """).strip()


# ---------------------------------------------------------------------------
# DeepSeek API call
# ---------------------------------------------------------------------------

DEEPSEEK_API_URL = "https://api.deepseek.com/chat/completions"
MODEL            = "deepseek-chat"


def _call_deepseek(prompt: str, verbose: bool = False) -> tuple[dict, dict]:
    """
    Low-level helper: sends one prompt, returns (parsed_json, usage_dict).

    Raises:
        EnvironmentError: if DEEPSEEK_API_KEY is missing.
        RuntimeError:     on network or API errors.
        ValueError:       if the model returns unparseable JSON.
    """
    api_key = os.environ.get("DEEPSEEK_API_KEY")
    if not api_key:
        raise EnvironmentError(
            "DEEPSEEK_API_KEY is not set.\n"
            "Add it to a .env file in the same directory as this script:\n"
            "    DEEPSEEK_API_KEY=sk-..."
        )

    payload = {
        "model": MODEL,
        "max_tokens": 300,
        "temperature": 0.2,         # low temperature → consistent scores
        "messages": [
            {"role": "system", "content": get_system_prompt()},
            {"role": "user",   "content": prompt},
        ],
    }

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}",
    }

    try:
        response = requests.post(
            DEEPSEEK_API_URL,
            json=payload,
            headers=headers,
            timeout=60,
        )
        response.raise_for_status()
    except requests.exceptions.HTTPError as e:
        try:
            msg = e.response.json().get("error", {}).get("message", e.response.text)
        except ValueError:
            msg = e.response.text
        raise RuntimeError(f"DeepSeek API error {e.response.status_code}: {msg}") from e
    except requests.exceptions.ConnectionError as e:
        raise RuntimeError(f"Network error — could not reach DeepSeek API: {e}") from e
    except requests.exceptions.Timeout:
        raise RuntimeError("Request timed out after 60 seconds.") from None

    data    = response.json()
    content = data["choices"][0]["message"]["content"].strip()
    usage   = data.get("usage", {})

    # Strip accidental markdown fences the model may add
    if content.startswith("```"):
        content = content.split("```")[1]
        if content.startswith("json"):
            content = content[4:]

    try:
        parsed = json.loads(content)
    except json.JSONDecodeError as e:
        raise ValueError(
            f"Model returned non-JSON response:\n{content}"
        ) from e

    return parsed, usage


def score_item(item: NewsItem, verbose: bool = False) -> ScoredItem:
    """
    Scores a single NewsItem.  Returns a ScoredItem with all sub-scores,
    the weighted 'score', and a 'reasoning' string.
    """
    raw, usage = _call_deepseek(build_user_prompt(item), verbose=verbose)

    if verbose:
        print(
            f"    [Token usage] prompt={usage.get('prompt_tokens','?')}  "
            f"completion={usage.get('completion_tokens','?')}  "
            f"total={usage.get('total_tokens','?')}",
            file=sys.stderr,
        )

    # Validate expected keys
    required = {"ai_relevance", "business_relevance",
                "viral_potential", "audience_fit", "reasoning"}
    missing = required - raw.keys()
    if missing:
        raise ValueError(f"Model response missing fields: {missing}")

    sub_scores = {k: int(raw[k]) for k in WEIGHTS}
    raw_score = weighted_score(sub_scores)

    # Topic & Brand Diversity System: penalize recently published subjects (e.g. OpenAI)
    try:
        recent_titles = db_utils.get_recent_published_titles(limit=5)
        text_lower = (item["title"] + " " + item["summary"]).lower()
        openai_count = sum(1 for t in recent_titles if any(k in t.lower() for k in ["openai", "chatgpt", "gpt"]))
        
        if any(k in text_lower for k in ["openai", "chatgpt", "gpt-5", "gpt-4"]) and openai_count >= 1:
            penalty = 20.0 * openai_count
            final_score = max(10.0, raw_score - penalty)
            print(f"  [Topic Diversity] Applied -{penalty:.0f} pts penalty to OpenAI topic (recent occurrences: {openai_count}).", file=sys.stderr)
        else:
            final_score = raw_score
    except Exception:
        final_score = raw_score

    result = ScoredItem(
        title=item["title"],
        summary=item["summary"],
        source=item["source"],
        **sub_scores,
        score=final_score,
        reasoning=raw["reasoning"],
    )
    
    # Preserve topic_id if present
    if "topic_id" in item:
        result["topic_id"] = item["topic_id"]
        
    return result


# ---------------------------------------------------------------------------
# Batch scoring  (top 30 % or top 30)
# ---------------------------------------------------------------------------

def score_and_filter(
    items: list[NewsItem],
    verbose: bool = False,
) -> list[ScoredItem]:
    """
    Scores every item, sorts by score descending, then returns the
    top 30 % of items (minimum 1) or top 30, whichever is fewer.
    """
    if not items:
        return []

    scored: list[ScoredItem] = []
    for i, item in enumerate(items, 1):
        label = item["title"][:60] + ("…" if len(item["title"]) > 60 else "")
        print(f"  Scoring [{i}/{len(items)}]: {label}", file=sys.stderr)
        try:
            scored.append(score_item(item, verbose=verbose))
        except Exception as exc:
            print(f"  ⚠️  Skipped (error): {exc}", file=sys.stderr)

    scored.sort(key=lambda x: x["score"], reverse=True)

    db_writes = 0
    db_fails = 0
    
    for item in scored:
        topic_id = item.get("topic_id")
        if topic_id:
            try:
                db_utils.insert_relevance_score(
                    topic_id=topic_id,
                    ai_relevance=item["ai_relevance"],
                    business_relevance=item["business_relevance"],
                    viral_potential=item["viral_potential"],
                    audience_fit=item["audience_fit"],
                    final_score=item["score"],
                    reasoning=item["reasoning"]
                )
                db_writes += 1
            except Exception as exc:
                print(f"  ⚠️  DB write failed for topic {topic_id}: {exc}", file=sys.stderr)
                db_fails += 1
                
    if db_writes > 0 or db_fails > 0:
        print(f"  Written to Database   : {db_writes} successful, {db_fails} failed", file=sys.stderr)

    cutoff = max(1, math.ceil(len(scored) * 0.30))
    cutoff = min(cutoff, 30)
    return scored[:cutoff]


# ---------------------------------------------------------------------------
# Pretty printing
# ---------------------------------------------------------------------------

SCORE_BAR_WIDTH = 20


def _bar(value: float, width: int = SCORE_BAR_WIDTH) -> str:
    filled = round(value / 100 * width)
    return "█" * filled + "░" * (width - filled)


def _score_label(score: float) -> str:
    if score >= 80:
        return "🟢 HIGH"
    if score >= 55:
        return "🟡 MED "
    return "🔴 LOW "


def print_scored_item(item: ScoredItem, rank: int) -> None:
    sep = "─" * 72
    print(f"\n  #{rank}  {_score_label(item['score'])}  Score: {item['score']:5.1f}/100"
          f"  {_bar(item['score'])}")
    print(f"  Title   : {item['title']}")
    print(f"  Source  : {item['source']}")
    print(f"  Reason  : {item['reasoning']}")
    print(f"  {sep}")
    print(
        f"  AI relevance       {item['ai_relevance']:3d}/100  "
        f"{_bar(item['ai_relevance'], 15)}  (×30%)"
    )
    print(
        f"  Business relevance {item['business_relevance']:3d}/100  "
        f"{_bar(item['business_relevance'], 15)}  (×30%)"
    )
    print(
        f"  Viral potential    {item['viral_potential']:3d}/100  "
        f"{_bar(item['viral_potential'], 15)}  (×20%)"
    )
    print(
        f"  Audience fit       {item['audience_fit']:3d}/100  "
        f"{_bar(item['audience_fit'], 15)}  (×20%)"
    )


# ---------------------------------------------------------------------------
# Test cases
# ---------------------------------------------------------------------------

TEST_ITEMS: list[NewsItem] = [
    # 1. Clearly relevant — AI automation for SMEs
    NewsItem(
        title="Zapier launches AI-powered workflow builder that writes automations from plain English",
        summary=(
            "Zapier's new AI feature lets non-technical business owners describe a workflow "
            "in plain English — e.g. 'When a lead fills my form, add them to HubSpot and "
            "send a Slack alert' — and it builds the automation instantly. Early users "
            "report building 10-step workflows in under 2 minutes."
        ),
        source="https://zapier.com/blog/ai-workflow-builder",
    ),
    # 2. Clearly relevant — AI in education
    NewsItem(
        title="UNESCO report: AI tutors cut learning gaps by 40% in under-resourced schools",
        summary=(
            "A UNESCO study across 12 countries found that AI-powered tutoring tools "
            "reduced learning outcome gaps between high- and low-income students by 40%. "
            "The tools adapt lesson difficulty in real-time and provide teachers with "
            "actionable dashboards showing each student's progress."
        ),
        source="https://unesco.org/ai-education-report-2024",
    ),
    # 3. Clearly relevant — AI hiring tools
    NewsItem(
        title="Greenhouse integrates GPT-4 to auto-score and rank job applicants",
        summary=(
            "HR platform Greenhouse now uses GPT-4 to automatically score incoming "
            "resumes against job descriptions, rank candidates, and draft personalised "
            "rejection or interview emails — cutting recruiter review time by 65%."
        ),
        source="https://greenhouse.com/blog/gpt4-hiring-assistant",
    ),
    # 4. Marginally relevant — AI in a different sector (healthcare)
    NewsItem(
        title="DeepMind's AlphaFold 3 predicts drug-protein interactions with 90% accuracy",
        summary=(
            "Google DeepMind's AlphaFold 3 can now model how drug molecules bind to "
            "proteins, achieving 90% accuracy on benchmark datasets. Pharmaceutical "
            "companies are using it to cut early-stage drug discovery timelines from "
            "years to months."
        ),
        source="https://deepmind.google/research/alphafold3",
    ),
    # 5. Irrelevant — sports / no AI/business angle
    NewsItem(
        title="India wins ICC Cricket World Cup 2024 in thrilling final against Australia",
        summary=(
            "India defeated Australia by 6 wickets in the ICC Cricket World Cup 2024 "
            "final held in Barbados. Virat Kohli scored an unbeaten 76 to guide India "
            "to victory, ending the country's 11-year wait for a major ICC title."
        ),
        source="https://icc-cricket.com/world-cup-2024-final",
    ),
]


def run_tests(verbose: bool = False) -> None:
    """Scores all 5 test items individually, then shows the filtered top-30% result."""
    separator = "=" * 72

    # ── Phase 1: score every item individually and print detail ──────────────
    print(f"\n{separator}")
    print("  ADVAITA RELEVANCE AGENT — TEST SUITE  (DeepSeek / deepseek-chat)")
    print(f"  {len(TEST_ITEMS)} items · Weights: AI 30% · Business 30% · Viral 20% · Fit 20%")
    print(separator)

    print("\n  Scoring all items…", file=sys.stderr)

    individual_results: list[ScoredItem] = []
    for i, item in enumerate(TEST_ITEMS, 1):
        label = item["title"][:65] + ("…" if len(item["title"]) > 65 else "")
        print(f"\n  Scoring [{i}/{len(TEST_ITEMS)}]: {label}", file=sys.stderr)
        try:
            result = score_item(item, verbose=verbose)
            individual_results.append(result)
        except EnvironmentError as exc:
            print(f"\nERROR: {exc}", file=sys.stderr)
            sys.exit(1)
        except Exception as exc:
            print(f"  ❌ FAILED: {exc}")
            # Append a zero-score placeholder so rankings stay meaningful
            individual_results.append(
                ScoredItem(
                    title=item["title"], summary=item["summary"], source=item["source"],
                    ai_relevance=0, business_relevance=0,
                    viral_potential=0, audience_fit=0,
                    score=0.0, reasoning=f"ERROR: {exc}",
                )
            )

    # ── Phase 2: print each result in detail ──────────────────────────────────
    print(f"\n{separator}")
    print("  PER-ITEM SCORES")
    print(separator)
    for rank, item in enumerate(
        sorted(individual_results, key=lambda x: x["score"], reverse=True), 1
    ):
        print_scored_item(item, rank)

    # ── Phase 3: apply top-30% filter and show final output ──────────────────
    sorted_all = sorted(individual_results, key=lambda x: x["score"], reverse=True)
    cutoff = max(1, math.ceil(len(sorted_all) * 0.30))
    cutoff = min(cutoff, 30)
    top = sorted_all[:cutoff]

    print(f"\n{separator}")
    print(f"  TOP-30% FILTER  →  keeping {cutoff} of {len(sorted_all)} items")
    print(separator)
    for rank, item in enumerate(top, 1):
        bar = _bar(item["score"])
        label = _score_label(item["score"])
        print(
            f"  #{rank:2d}  {label}  {item['score']:5.1f}/100  {bar}  "
            f"{item['title'][:50]}{'…' if len(item['title']) > 50 else ''}"
        )

    # ── Phase 4: sanity checks ────────────────────────────────────────────────
    print(f"\n{separator}")
    print("  SANITY CHECKS")
    print(separator)

    scores = {item["title"]: item["score"] for item in individual_results}

    # Expect: automation/education/hiring > sports
    relevant_titles = [TEST_ITEMS[0]["title"], TEST_ITEMS[1]["title"], TEST_ITEMS[2]["title"]]
    irrelevant_title = TEST_ITEMS[4]["title"]

    checks = [
        (
            "Zapier > Cricket (SME automation > sports)",
            scores.get(TEST_ITEMS[0]["title"], 0) > scores.get(TEST_ITEMS[4]["title"], 0),
        ),
        (
            "UNESCO > Cricket (education > sports)",
            scores.get(TEST_ITEMS[1]["title"], 0) > scores.get(TEST_ITEMS[4]["title"], 0),
        ),
        (
            "Greenhouse > Cricket (hiring > sports)",
            scores.get(TEST_ITEMS[2]["title"], 0) > scores.get(TEST_ITEMS[4]["title"], 0),
        ),
        (
            "AlphaFold (marginal) > Cricket (irrelevant)",
            scores.get(TEST_ITEMS[3]["title"], 0) > scores.get(TEST_ITEMS[4]["title"], 0),
        ),
        (
            "Top-30% filter kept exactly 2 items (ceil(5 × 0.30) = 2)",
            len(top) == 2,
        ),
    ]

    passed = 0
    for label, ok in checks:
        status = "✅ PASS" if ok else "❌ FAIL"
        print(f"  {status}  {label}")
        if ok:
            passed += 1

    print(f"\n{separator}")
    print(f"  Results: {passed}/{len(checks)} sanity checks passed")
    print(f"{separator}\n")


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="relevance_agent.py",
        description=(
            "Score news items for relevance to Advaita's content strategy.\n"
            "Returns the top 30% of items (max 30), sorted by score.\n"
            "Requires DEEPSEEK_API_KEY in a .env file next to this script."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=textwrap.dedent("""\
            Setup:
              1. pip install requests python-dotenv
              2. Create .env in the same folder:
                     DEEPSEEK_API_KEY=sk-...

            Examples:
              # Run sanity tests:
              python relevance_agent.py --run-tests --verbose

              # Score a JSON file of news items:
              python relevance_agent.py --input news.json

              # JSON output (for pipelines):
              python relevance_agent.py --input news.json --json
        """),
    )

    parser.add_argument(
        "--run-tests", action="store_true",
        help="Run the 5 hardcoded test items and validate scoring logic.",
    )
    parser.add_argument(
        "--input", type=str, metavar="FILE",
        help="Path to a JSON file containing a list of news items "
             "(each with 'title', 'summary', 'source').",
    )
    parser.add_argument(
        "--verbose", action="store_true",
        help="Print token usage per API call to stderr.",
    )
    parser.add_argument(
        "--json", action="store_true", dest="output_json",
        help="Output results as JSON (--input mode only).",
    )

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if args.run_tests:
        run_tests(verbose=args.verbose)
        return

    if not args.input:
        parser.error("Provide --input <file.json> or use --run-tests.")

    # Load items from file
    try:
        with open(args.input, encoding="utf-8") as f:
            raw_items: list[dict] = json.load(f)
    except FileNotFoundError:
        print(f"ERROR: File not found: {args.input}", file=sys.stderr)
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"ERROR: Invalid JSON in {args.input}: {e}", file=sys.stderr)
        sys.exit(1)

    # Validate structure
    for i, item in enumerate(raw_items):
        for field in ("title", "summary", "source"):
            if field not in item:
                print(
                    f"ERROR: Item #{i+1} is missing the '{field}' field.",
                    file=sys.stderr,
                )
                sys.exit(1)

    try:
        top_items = score_and_filter(raw_items, verbose=args.verbose)
    except EnvironmentError as exc:
        print(f"\nERROR: {exc}", file=sys.stderr)
        sys.exit(1)
    except RuntimeError as exc:
        print(f"\nERROR: {exc}", file=sys.stderr)
        sys.exit(1)

    if args.output_json:
        print(json.dumps(top_items, indent=2, ensure_ascii=False))
    else:
        separator = "=" * 72
        print(f"\n{separator}")
        print(f"  ADVAITA RELEVANCE SCORES — TOP {len(top_items)} ITEMS")
        print(separator)
        for rank, item in enumerate(top_items, 1):
            print_scored_item(item, rank)
        print(f"\n{separator}\n")


if __name__ == "__main__":
    main()
