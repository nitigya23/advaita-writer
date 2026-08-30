"""
writer_agent.py
---------------
Generates LinkedIn posts for Advaita ("AI + Automation + Applied Innovation")
using the DeepSeek Chat API via the `requests` library.

Usage:
    python writer_agent.py --headline "..." --summary "..." [--source-url "..."]
    python writer_agent.py --run-tests [--verbose]

Requirements:
    pip install requests python-dotenv

Environment:
    Create a .env file in the same directory with:
        DEEPSEEK_API_KEY=sk-...
"""

import os
import sys
import json
import argparse
import textwrap
from typing import TypedDict, NotRequired, Optional

import requests
from dotenv import load_dotenv

import db_utils

# Load .env from the same directory as this script
load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))


# ---------------------------------------------------------------------------
# Types
# ---------------------------------------------------------------------------

class NewsInput(TypedDict):
    headline: str
    summary: str
    source_url: str
    content_pillar: NotRequired[str]
    angle: NotRequired[str]
    suggested_tone: NotRequired[str]
    topic_id: NotRequired[int]


class WriterOutput(TypedDict):
    post_text: str
    draft_id: Optional[int]


# ---------------------------------------------------------------------------
# Prompt construction
# ---------------------------------------------------------------------------

def get_system_prompt() -> str:
    try:
        memory = db_utils.get_brand_memory()
        positioning = memory.get("positioning", "AI + Automation + Applied Innovation")
        # Override the target ICP from DB to force focus on developers, working professionals, and students
        target_icp = "developers, working professionals, and students"
    except Exception:
        positioning = "AI + Automation + Applied Innovation"
        target_icp = "developers, working professionals, and students"

    rl_feedback = ""
    try:
        import analytics_agent
        rl_feedback = analytics_agent.get_rl_feedback_prompt()
    except Exception:
        rl_feedback = ""

    return f"""\
You are an expert LinkedIn content strategist writing posts about AI, engineering, and business strategy for a professional audience interested in tech, innovation, and real productivity.

For EVERY post, follow this exact MASTERCLASS NARRATIVE WRITING STYLE (based on real business observations, crisp storytelling, and unvarnished truths):

1. REAL-WORLD OBSERVED HOOK (Lines 1-2): Start with a specific, real data point or observed situation (e.g. "Ramp pulled the AI spending numbers on 70,000 companies..."). Add a double line break immediately after.
2. CONTRARIAN PIVOT: Challenge the conventional interpretation (e.g. "Most people read it as a money story... I don't think that's it.").
3. HUMAN NARRATIVE & DIALOGUE: Tell a short, authentic story from the room or trenches (e.g. "Here's what I see when I sit with an owner... And the room goes quiet.").
4. THE UNVARNISHED INSIGHT: State the underlying operational or technical truth clearly (e.g. "You can't hand that to anything. Not a new hire. Not a contractor. Not AI... It's the natural ceiling of a business with nothing written down.").
5. PUNCHLINE / MIC DROP CONCLUSION: End with 1-2 sharp, memorable sentences that stick (e.g. "The companies at the top of that chart didn't find better AI. They wrote their work down first. You can't automate a process that only exists in someone's head.").

Formatting & Rules:
- Short, natural 1-2 line paragraphs with double line breaks between EVERY paragraph.
- Written in genuine first-person ("I", "we") like a seasoned founder/engineer sharing real observations.
- NO artificial section labels (do NOT write "Hook:", "Insight:", "Conclusion:").
- NO meta notes or timing flags (do NOT write "[Ready for 12:00 PM...]").
- 150-280 words total.
- 3-5 clean, high-relevance hashtags on a separate line at the end.
{rl_feedback}
"""


def build_user_prompt(news: NewsInput) -> str:
    source_line = f"Source URL: {news['source_url']}" if news.get("source_url") else ""
    
    strategy_instructions = ""
    if news.get('content_pillar') or news.get('angle') or news.get('suggested_tone'):
        pillar = news.get('content_pillar', 'Not specified')
        angle = news.get('angle', 'Not specified')
        tone = news.get('suggested_tone', 'Not specified')
        strategy_instructions = f"""
        CONTENT STRATEGY
        - Content Pillar: {pillar}
        - Specific Angle: {angle}
        - Tone: {tone}
        
        Write this as a {pillar} post with a {tone} tone, focusing on this specific angle: {angle}.
        """
        
    return textwrap.dedent(f"""\
        Write a LinkedIn post for Advaita based on the following news item.

        Headline: {news['headline']}
        Summary:  {news['summary']}
        {source_line}
        {strategy_instructions}
        Return ONLY the post text as natural paragraphs separated by blank lines.
        No labels (like "Hook:"), no preamble, no metadata, no extra commentary.
    """).strip()


# ---------------------------------------------------------------------------
# Core generation function
# ---------------------------------------------------------------------------

DEEPSEEK_API_URL = "https://api.deepseek.com/chat/completions"
MODEL = "deepseek-chat"


def generate_linkedin_post(news: NewsInput, verbose: bool = False, dry_run: bool = False) -> WriterOutput:
    """
    Calls the DeepSeek Chat API via `requests` and returns the generated post and draft ID.

    Args:
        news:    A dict with keys 'headline', 'summary', 'source_url'.
        verbose: If True, prints token usage info to stderr.
        dry_run: If True, skips API call and database writes.

    Returns:
        A WriterOutput dict containing the generated LinkedIn post and draft_id.

    Raises:
        EnvironmentError: If DEEPSEEK_API_KEY is missing from the .env file.
        RuntimeError:     On API-level or network failures.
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
        "max_tokens": 600,
        "messages": [
            {"role": "system", "content": get_system_prompt()},
            {"role": "user",   "content": build_user_prompt(news)},
        ],
    }

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}",
    }

    if dry_run:
        post_text = "This is a dry run hook.\n\nThis is a dry run insight.\n\nThis is why it matters.\n\nHere is our perspective.\n\nLet's talk."
        return {"post_text": post_text, "draft_id": None}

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

    response_data = response.json()

    if verbose:
        usage = response_data.get("usage", {})
        print(
            f"[Token usage] prompt={usage.get('prompt_tokens', '?')}  "
            f"completion={usage.get('completion_tokens', '?')}  "
            f"total={usage.get('total_tokens', '?')}",
            file=sys.stderr,
        )

    post_text = response_data["choices"][0]["message"]["content"].strip()
    
    draft_id = None
    topic_id = news.get("topic_id")
    if not topic_id:
        print(f"  ⚠️  Skipping DB write for item '{news.get('headline', '')[:30]}...': no topic_id", file=sys.stderr)
    else:
        try:
            draft_id = db_utils.insert_draft(
                topic_id=topic_id,
                post_text=post_text,
                version=1,
                parent_draft_id=None
            )
        except Exception as e:
            print(f"  ⚠️  DB write failed for item '{news.get('headline', '')[:30]}...': {e}", file=sys.stderr)

    return {"post_text": post_text, "draft_id": draft_id}


# ---------------------------------------------------------------------------
# Output format validation helpers
# ---------------------------------------------------------------------------

EXPECTED_SECTIONS = [
    "Hook",
    "Insight",
    "Why it matters",
    "Advaita perspective",
    "CTA",
]


def validate_sections(post: str) -> list[str]:
    """
    Returns a list of missing section labels. Since we removed labels, this always returns empty.
    """
    return []


def print_post_formatted(post: str) -> None:
    """Pretty-prints a post."""
    sep = "─" * 70
    print(f"\n{sep}")
    print("  GENERATED LINKEDIN POST — ADVAITA")
    print(sep)
    print()
    for line in post.splitlines():
        print(f"  {line}")
    print()
    print(sep)
    word_count = len(post.split())
    print(f"  Word count : {word_count}")
    missing = validate_sections(post)
    if missing:
        print(f"  ⚠️  Missing sections: {', '.join(missing)}")
    print(f"{sep}\n")


# ---------------------------------------------------------------------------
# Test cases
# ---------------------------------------------------------------------------

TEST_CASES: list[dict] = [
    {
        "label": "Test 1 — SME Automation (AI agents for business ops)",
        "input": NewsInput(
            headline="OpenAI launches GPT-4o with real-time voice and vision capabilities",
            summary=(
                "OpenAI's GPT-4o can process audio, vision, and text simultaneously "
                "with near-instant response times. Businesses can now build voice-driven "
                "customer service bots, visual inspection tools, and automated reporting "
                "systems without writing complex pipelines."
            ),
            source_url="https://openai.com/index/hello-gpt-4o",
        ),
    },
    {
        "label": "Test 2 — Education sector (AI-powered personalised learning)",
        "input": NewsInput(
            headline="Khan Academy's Khanmigo AI tutor shows 30% improvement in student math scores",
            summary=(
                "A six-month study of Khanmigo — Khan Academy's AI tutoring assistant — "
                "found students using it scored 30% higher on standardised math assessments "
                "compared to control groups. The AI adapts difficulty in real-time and "
                "provides Socratic-style hints instead of giving away answers."
            ),
            source_url="https://www.khanacademy.org/khan-labs",
        ),
    },
    {
        "label": "Test 3 — Recruitment/Hiring (AI resume screening)",
        "input": NewsInput(
            headline="LinkedIn rolls out AI-powered hiring assistant that shortlists candidates in minutes",
            summary=(
                "LinkedIn's new AI hiring assistant can screen thousands of applicant "
                "profiles, rank them by job-fit scores, and draft personalised outreach "
                "messages — cutting average time-to-shortlist from 5 days to under 2 hours. "
                "It also flags potential bias in job descriptions before posting."
            ),
            source_url="https://news.linkedin.com/2024/ai-hiring-assistant",
        ),
    },
]


def run_tests(verbose: bool = False) -> None:
    """Runs all hardcoded test cases and prints results."""
    separator = "=" * 70
    print(f"\n{separator}")
    print("  ADVAITA LINKEDIN POST GENERATOR — TEST SUITE  (DeepSeek)")
    print(separator)

    passed = 0
    for i, tc in enumerate(TEST_CASES, 1):
        print(f"\n{'─' * 70}")
        print(f"  {tc['label']}")
        print(f"{'─' * 70}")
        print(f"  Headline : {tc['input']['headline']}")
        print()

        try:
            result = generate_linkedin_post(tc["input"], verbose=verbose)
            post = result["post_text"]

            # Print the post with section highlighting
            for line in post.splitlines():
                prefix = "  ▸ " if any(line.startswith(s) for s in EXPECTED_SECTIONS) else "    "
                print(f"{prefix}{line}")
            print()

            missing = validate_sections(post)
            word_count = len(post.split())

            if not missing:
                status = "✅ PASS"
                passed += 1
            else:
                status = f"⚠️  MISSING SECTIONS: {', '.join(missing)}"

            print(f"  [{status}]  Word count: {word_count}")

        except Exception as exc:
            print(f"  ❌ FAILED: {exc}")

    print(f"\n{separator}")
    print(f"  Results: {passed}/{len(TEST_CASES)} passed")
    print(f"{separator}\n")


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="writer_agent.py",
        description=(
            "Generate a LinkedIn post for Advaita from an AI/tech news item.\n"
            "Uses the DeepSeek Chat API (`requests` + `python-dotenv`).\n"
            "Requires DEEPSEEK_API_KEY in a .env file next to this script."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=textwrap.dedent("""\
            Setup:
              1. pip install requests python-dotenv
              2. Create .env in the same folder:
                     DEEPSEEK_API_KEY=sk-...

            Examples:
              # Single post:
              python writer_agent.py --headline "AI cuts invoice processing by 80%%" --summary "..."

              # Run all 3 test cases with token usage:
              python writer_agent.py --run-tests --verbose

              # JSON output (for pipelines):
              python writer_agent.py --headline "..." --summary "..." --json
        """),
    )

    parser.add_argument("--headline",    type=str, help="News headline (required unless --run-tests).")
    parser.add_argument("--summary",     type=str, help="Short summary of the news item.")
    parser.add_argument("--source-url",  type=str, default="", help="Optional URL to the source article.")
    parser.add_argument("--pillar",      type=str, help="Optional content pillar.")
    parser.add_argument("--angle",       type=str, help="Optional specific angle.")
    parser.add_argument("--tone",        type=str, help="Optional suggested tone.")
    parser.add_argument("--topic-id",    type=int, help="Optional topic ID for database linkage.")
    parser.add_argument("--run-tests",   action="store_true", help="Run the 3 hardcoded test cases.")
    parser.add_argument("--verbose",     action="store_true", help="Print token usage info to stderr.")
    parser.add_argument("--dry-run",     action="store_true", help="Skip API call and database writes.")
    parser.add_argument("--json",        action="store_true", dest="output_json",
                        help="Output result as JSON (single-post mode only).")

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if args.run_tests:
        run_tests(verbose=args.verbose)
        return

    if not args.headline or not args.summary:
        parser.error("--headline and --summary are required (or use --run-tests).")

    news: NewsInput = {
        "headline": args.headline,
        "summary":  args.summary,
        "source_url": args.source_url or "",
    }
    if args.pillar:
        news["content_pillar"] = args.pillar
    if args.angle:
        news["angle"] = args.angle
    if args.tone:
        news["suggested_tone"] = args.tone
    if args.topic_id is not None:
        news["topic_id"] = args.topic_id

    try:
        result = generate_linkedin_post(news, verbose=args.verbose, dry_run=args.dry_run)
        post = result["post_text"]
    except EnvironmentError as exc:
        print(f"\nERROR: {exc}", file=sys.stderr)
        sys.exit(1)
    except RuntimeError as exc:
        print(f"\nERROR: {exc}", file=sys.stderr)
        sys.exit(1)

    if args.output_json:
        word_count = len(post.split())
        missing = validate_sections(post)
        print(json.dumps({
            "post": post,
            "word_count": word_count,
            "missing_sections": missing,
        }, indent=2))
    else:
        print_post_formatted(post)


if __name__ == "__main__":
    main()
