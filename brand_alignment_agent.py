"""
brand_alignment_agent.py
------------------------
Validates Advaita LinkedIn drafts before human review.
Uses DeepSeek Chat API to score drafts based on brand guidelines.

Criteria:
  - Not generic (feels specifically like Advaita)
  - Aligned with "AI + Automation + Applied Innovation"
  - Core insight is strong, not superficial
  - Not overly promotional/salesy
  - Flags if the source item likely lacked real content
  - Flags unsupported claims/hallucinations not reasonably inferable from the original source summary

Usage:
    python brand_alignment_agent.py --run-tests [--verbose]
    python brand_alignment_agent.py --input data/daily_drafts_XYZ.json [--verbose] [--json]

Requirements:
    pip install requests python-dotenv
"""

from __future__ import annotations

import os
import sys
import json
import argparse
import textwrap
from typing import TypedDict, Optional

import requests
from dotenv import load_dotenv

import db_utils

load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))


# ---------------------------------------------------------------------------
# Types
# ---------------------------------------------------------------------------

class DraftItem(TypedDict, total=False):
    rank: int
    score: float
    title: str
    summary: str
    source_url: str
    post: str
    topic_id: int
    draft_id: int


class BrandCheck(TypedDict):
    verdict: str     # "PASS" or "REJECT"
    reasoning: str


class ValidatedDraft(DraftItem):
    brand_check: BrandCheck


# ---------------------------------------------------------------------------
# Prompts
# ---------------------------------------------------------------------------

def get_system_prompt() -> str:
    try:
        memory = db_utils.get_brand_memory()
        positioning = memory.get("positioning", "AI + Automation + Applied Innovation")
    except Exception:
        positioning = "AI + Automation + Applied Innovation"

    return f"""\
You are the Editor-in-Chief for **Advaita**, a brand positioned as
"{positioning}".

Your job is to review LinkedIn drafts and act as a strict gatekeeper.
Only the best, highly-aligned drafts should pass.

Review the given draft against these criteria:
1. Is it generic? Could this have been written by any random company, or does it feel specifically like Advaita?
2. Is it aligned with the "{positioning}" positioning?
3. Is the core insight strong, or superficial/fluff?
4. Is it too promotional/salesy? (It should be insightful, not a hard pitch).
5. Does it look like the source item lacked real content? (e.g. if the draft just repeats a title or says "No description provided").
6. Are there unsupported claims? Compare the post's specific factual claims against the original source summary. If the post states specifics (numbers, features, functionality, outcomes) that are NOT present in or reasonably inferable from the source title and summary, flag this as a REJECT and name the unsupported claim.

Your verdict must be exactly "PASS" or "REJECT".

Return ONLY a valid JSON object — no markdown fences, no extra text:
{{
  "verdict": "<PASS or REJECT>",
  "reasoning": "<1-2 concise sentences explaining the verdict based on the criteria above>"
}}
"""


def build_user_prompt(draft: DraftItem) -> str:
    return textwrap.dedent(f"""\
        Review this LinkedIn draft.
        
        Title (Original news): {draft.get('title', 'N/A')}
        Summary (Original news): {draft.get('summary', 'N/A')}
        Source URL: {draft.get('source_url', 'N/A')}
        
        Draft Post Text:
        {draft.get('post', 'N/A')}
    """).strip()


# ---------------------------------------------------------------------------
# DeepSeek API call
# ---------------------------------------------------------------------------

DEEPSEEK_API_URL = "https://api.deepseek.com/chat/completions"
MODEL            = "deepseek-chat"


def _call_deepseek(prompt: str, verbose: bool = False) -> tuple[dict, dict]:
    """Sends one prompt, returns (parsed_json, usage_dict)."""
    api_key = os.environ.get("DEEPSEEK_API_KEY")
    if not api_key:
        raise EnvironmentError(
            "DEEPSEEK_API_KEY is not set.\n"
            "Add it to a .env file in the same directory as this script:\n"
            "    DEEPSEEK_API_KEY=sk-..."
        )

    payload = {
        "model": MODEL,
        "max_tokens": 200,
        "temperature": 0.1,  # Low temp for strict, consistent evaluations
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
        response = requests.post(DEEPSEEK_API_URL, json=payload, headers=headers, timeout=60)
        response.raise_for_status()
    except requests.exceptions.HTTPError as e:
        try:
            msg = e.response.json().get("error", {}).get("message", e.response.text)
        except ValueError:
            msg = e.response.text
        raise RuntimeError(f"DeepSeek API error {e.response.status_code}: {msg}") from e
    except Exception as e:
        raise RuntimeError(f"Network error: {e}") from e

    data = response.json()
    content = data["choices"][0]["message"]["content"].strip()
    usage = data.get("usage", {})

    if content.startswith("```"):
        content = content.split("```")[1]
        if content.startswith("json"):
            content = content[4:]

    try:
        parsed = json.loads(content)
    except json.JSONDecodeError as e:
        raise ValueError(f"Model returned non-JSON response:\n{content}") from e

    return parsed, usage


def validate_draft(draft: DraftItem, verbose: bool = False, dry_run: bool = False) -> ValidatedDraft:
    """Evaluates a single draft and enriches it with a brand_check."""
    raw, usage = _call_deepseek(build_user_prompt(draft), verbose=verbose)

    if verbose:
        print(
            f"    [Token usage] prompt={usage.get('prompt_tokens','?')}  "
            f"completion={usage.get('completion_tokens','?')}  "
            f"total={usage.get('total_tokens','?')}",
            file=sys.stderr,
        )

    required = {"verdict", "reasoning"}
    missing = required - raw.keys()
    if missing:
        raise ValueError(f"Model response missing fields: {missing}")
        
    verdict = raw["verdict"].upper()
    if verdict not in ("PASS", "REJECT"):
        verdict = "REJECT" # default to reject if confused

    validated = dict(draft)  # copy original keys
    validated["brand_check"] = {
        "verdict": verdict,
        "reasoning": raw["reasoning"].strip()
    }
    
    if not dry_run:
        topic_id = draft.get("topic_id")
        draft_id = draft.get("draft_id")
        
        if not draft_id:
            print(f"  ⚠️  Skipping DB write: no draft_id provided", file=sys.stderr)
        elif not topic_id:
            print(f"  ⚠️  Skipping DB write: no topic_id provided", file=sys.stderr)
        else:
            try:
                db_utils.insert_brand_check(draft_id=draft_id, verdict=verdict, reasoning=validated["brand_check"]["reasoning"])
            except Exception as e:
                print(f"  ⚠️  DB write failed: {e}", file=sys.stderr)
    
    return validated  # type: ignore


# ---------------------------------------------------------------------------
# Batch validation
# ---------------------------------------------------------------------------

def validate_all(drafts: list[DraftItem], verbose: bool = False, dry_run: bool = False) -> list[ValidatedDraft]:
    """
    Validates all drafts and sorts them:
    PASS items first (sorted by score desc), REJECT items second (sorted by score desc).
    """
    if not drafts:
        return []

    validated_items: list[ValidatedDraft] = []
    for i, draft in enumerate(drafts, 1):
        label = draft.get("title", "Unknown Title")[:60]
        print(f"  Validating [{i}/{len(drafts)}]: {label}", file=sys.stderr)
        try:
            result = validate_draft(draft, verbose=verbose, dry_run=dry_run)
            validated_items.append(result)
        except Exception as exc:
            print(f"  ⚠️  Skipped (error): {exc}", file=sys.stderr)

    # Sort logic: PASS before REJECT, then by original score descending
    validated_items.sort(
        key=lambda x: (
            0 if x.get("brand_check", {}).get("verdict") == "PASS" else 1,
            -float(x.get("score", 0.0))
        )
    )
    
    return validated_items


# ---------------------------------------------------------------------------
# Test Cases
# ---------------------------------------------------------------------------

TEST_DRAFTS: list[DraftItem] = [
    # 1. PASS - Strong, specific, on-brand
    {
        "rank": 1,
        "score": 95.5,
        "title": "OpenAI announces new enterprise automation APIs",
        "summary": "OpenAI has released a new suite of APIs designed to help enterprises process unstructured data seamlessly, cutting data pipeline times in half.",
        "source_url": "https://example.com/api",
        "post": textwrap.dedent("""\
            Hook: True automation just got significantly easier to deploy.
            Insight: OpenAI's new enterprise APIs cut data processing pipelines in half by handling unstructured inputs natively.
            Why it matters: For SMEs, this bridges the gap between raw AI potential and applied innovation, allowing small teams to scale operations without bloated engineering overhead.
            Advaita perspective: We see this as a critical shift from "AI experiments" to robust, everyday automation.
            CTA: How is your team handling unstructured data bottlenecks today?
        """)
    },
    # 2. PASS - Good insight, aligned
    {
        "rank": 2,
        "score": 90.0,
        "title": "Harvard study: AI tools boost manufacturing QA by 40%",
        "summary": "A comprehensive study by Harvard reveals that integrating computer vision AI tools into manufacturing quality assurance processes yields a 40% efficiency boost in mid-sized plants.",
        "source_url": "https://example.com/qa",
        "post": textwrap.dedent("""\
            Hook: Quality assurance isn't just about catching errors anymore—it's about predictive prevention.
            Insight: A new Harvard study shows AI-driven inspection tools are boosting QA efficiency by 40% in mid-sized manufacturing plants.
            Why it matters: Applied innovation in QA means less downtime and higher margins. By automating the visual inspection layer, teams can focus on root-cause problem solving rather than manual checks.
            Advaita perspective: This is exactly where AI proves its ROI on the factory floor.
            CTA: Are you using computer vision in your QA processes yet?
        """)
    },
    # 3. REJECT - Too promotional/salesy, generic
    {
        "rank": 3,
        "score": 85.0,
        "title": "The future of AI in business",
        "summary": "Experts suggest that AI will fundamentally change how businesses operate over the next decade.",
        "source_url": "https://example.com/business",
        "post": textwrap.dedent("""\
            Hook: You need AI to survive in today's fast-paced world!
            Insight: AI is very important and everyone needs to buy AI software right now before they go out of business.
            Why it matters: If you don't use AI, you will fail. We offer the absolute best solutions for your company.
            Advaita perspective: Contact Advaita today to buy our premium automation suite and save your business!
            CTA: Click the link below to schedule a sales demo right now!
        """)
    },
    # 4. REJECT - Thin content / GitHub repo issue
    {
        "rank": 4,
        "score": 40.0,
        "title": "Trending Repo: some-user / some-tool",
        "summary": "No description provided.",
        "source_url": "https://github.com/some-user/some-tool",
        "post": textwrap.dedent("""\
            Hook: There is a new trending repo on GitHub today.
            Insight: The repository is called some-user/some-tool and it has no description provided.
            Why it matters: It is trending on GitHub right now, which means a lot of developers are starring it.
            Advaita perspective: We love seeing new tools trend in the ecosystem, even if we don't know what they do.
            CTA: What do you think about this repository?
        """)
    },
    # 5. REJECT - Unsupported claims/hallucination
    {
        "rank": 5,
        "score": 30.0,
        "title": "New Tool Released",
        "summary": "No description provided.",
        "source_url": "https://github.com/some-user/new-tool",
        "post": textwrap.dedent("""\
            Hook: This new tool will revolutionize your entire marketing workflow.
            Insight: This powerful tool automatically generates marketing copy, optimizes SEO, and posts to 10 different social platforms, increasing engagement by 300%.
            Why it matters: SMEs can now replace their entire marketing agency with a single click, saving thousands of dollars a month.
            Advaita perspective: We've tested this and it's the most powerful applied innovation we've seen all year.
            CTA: Are you ready to fire your marketing agency?
        """)
    }
]


def run_tests(verbose: bool = False):
    separator = "=" * 72
    print(f"\n{separator}")
    print("  ADVAITA BRAND ALIGNMENT AGENT — TEST SUITE")
    print(separator)

    print("\n  Validating test drafts...", file=sys.stderr)
    
    try:
        results = validate_all(TEST_DRAFTS, verbose=verbose)
    except EnvironmentError as exc:
        print(f"\nERROR: {exc}", file=sys.stderr)
        sys.exit(1)
        
    print(f"\n{separator}")
    print("  VALIDATION RESULTS")
    print(separator)
    
    passed_checks = 0
    
    for i, res in enumerate(results, 1):
        check = res.get("brand_check", {})
        verdict = check.get("verdict", "ERROR")
        reasoning = check.get("reasoning", "No reasoning provided.")
        title = res.get("title", "Unknown")
        score = res.get("score", 0.0)
        
        # We know test 1 and 2 should PASS, 3, 4, and 5 should REJECT
        # validate_all sorts them, so we check title contents
        expected = "PASS" if "OpenAI" in title or "Harvard" in title else "REJECT"
        
        icon = "✅" if verdict == "PASS" else "❌"
        match_icon = "🟢" if verdict == expected else "🔴"
        
        if verdict == expected:
            passed_checks += 1
            
        print(f"\n  {icon} {verdict} | Score: {score} | {title}")
        print(f"     Reasoning: {reasoning}")
        print(f"     [Expected: {expected}] {match_icon}")
        
    print(f"\n{separator}")
    print(f"  Test Results: {passed_checks}/{len(TEST_DRAFTS)} expectations met.")
    print(f"{separator}\n")


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="brand_alignment_agent.py",
        description="Validates LinkedIn drafts against Advaita's brand guidelines.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    
    parser.add_argument("--run-tests", action="store_true", help="Run the 4 hardcoded test drafts.")
    parser.add_argument("--input", type=str, metavar="FILE", help="Path to a JSON file containing drafts.")
    parser.add_argument("--verbose", action="store_true", help="Print token usage per API call to stderr.")
    parser.add_argument("--json", action="store_true", dest="output_json", help="Output results as JSON.")
    parser.add_argument("--topic-id", type=int, help="Optional topic ID for database linkage.")
    parser.add_argument("--draft-id", type=int, help="Optional draft ID for database linkage.")
    parser.add_argument("--dry-run", action="store_true", help="Skip database writes.")
    
    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()
    
    if args.run_tests:
        run_tests(verbose=args.verbose)
        return
        
    if not args.input:
        parser.error("Provide --input <file.json> or use --run-tests.")
        
    try:
        with open(args.input, "r", encoding="utf-8") as f:
            drafts = json.load(f)
            
        # Apply CLI args if provided
        for draft in drafts:
            if args.topic_id is not None:
                draft["topic_id"] = args.topic_id
            if args.draft_id is not None:
                draft["draft_id"] = args.draft_id
    except Exception as e:
        print(f"ERROR: Failed to read input file: {e}", file=sys.stderr)
        sys.exit(1)
        
    try:
        validated = validate_all(drafts, verbose=args.verbose, dry_run=args.dry_run)
    except Exception as e:
        print(f"\nERROR: Validation failed: {e}", file=sys.stderr)
        sys.exit(1)
        
    if args.output_json:
        print(json.dumps(validated, indent=2, ensure_ascii=False))
        return
        
    separator = "=" * 72
    print(f"\n{separator}")
    print("  ADVAITA DRAFT VALIDATION REPORT")
    print(separator)
    
    current_section = None
    
    for item in validated:
        verdict = item.get("brand_check", {}).get("verdict", "ERROR")
        
        if verdict != current_section:
            print(f"\n  --- {verdict} SECTION ---")
            current_section = verdict
            
        icon = "✅" if verdict == "PASS" else "❌"
        print(f"\n  {icon} {verdict} | Score: {item.get('score', 0)} | {item.get('title')}")
        print(f"     Reasoning: {item.get('brand_check', {}).get('reasoning')}")

    print(f"\n{separator}\n")


if __name__ == "__main__":
    main()
