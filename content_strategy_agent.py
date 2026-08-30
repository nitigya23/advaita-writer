"""
content_strategy_agent.py
-------------------------
Determines content pillars, angles, and tones for news items to be 
turned into LinkedIn posts for Advaita ("AI + Automation + Applied Innovation").

Usage:
    python content_strategy_agent.py --input data/relevance_output.json
    python content_strategy_agent.py --run-tests --verbose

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
from typing import TypedDict, List

import requests
from dotenv import load_dotenv

import db_utils

if sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

# Load .env from the same directory as this script
load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))


# ---------------------------------------------------------------------------
# Types
# ---------------------------------------------------------------------------

class StrategyOutput(TypedDict):
    content_pillar: str
    angle: str
    suggested_tone: str


# ---------------------------------------------------------------------------
# Prompt construction
# ---------------------------------------------------------------------------

def get_system_prompt() -> str:
    try:
        memory = db_utils.get_brand_memory()
        positioning = memory.get("positioning", "AI + Automation + Applied Innovation")
        target_icp = memory.get("target_icp", "SMEs needing automation, educators, and hiring professionals")
    except Exception:
        positioning = "AI + Automation + Applied Innovation"
        target_icp = "SMEs needing automation, educators, and hiring professionals"

    return f"""\
You are a senior content strategist for **Advaita**, an "{positioning}" brand.
Your job is to analyze incoming news items and determine the best way to turn them into LinkedIn posts for our audience ({target_icp}).

You must determine three things:
1. content_pillar: Must be exactly one of: "AI News", "Business Use Case", "Case Study", "Founder Insight".
2. angle: A 1-2 sentence specific angle for the post. Do not just restate the news. Name the actual argument the post should make (e.g. "How this impacts AI automation businesses specifically").
3. suggested_tone: Must be exactly one of: "analytical", "provocative", "educational", "conversational". Pick the one that best fits the angle.

Return your analysis as a JSON object matching this exact schema:
{{
  "content_pillar": "...",
  "angle": "...",
  "suggested_tone": "..."
}}

CRITICAL: Return ONLY valid JSON. No markdown formatting, no backticks, no preamble.
"""

def build_user_prompt(item: dict) -> str:
    return textwrap.dedent(f"""\
        Analyze this news item for Advaita:

        Headline: {item.get('title', '')}
        Summary:  {item.get('summary', '')}
        Source:   {item.get('source', '')}
        Relevance Score: {item.get('score', 0)}
        Relevance Reasoning: {item.get('reasoning', '')}
    """).strip()


# ---------------------------------------------------------------------------
# Core generation function
# ---------------------------------------------------------------------------

DEEPSEEK_API_URL = "https://api.deepseek.com/chat/completions"
MODEL = "deepseek-chat"


def strategize_item(item: dict, verbose: bool = False) -> StrategyOutput:
    """
    Calls the DeepSeek Chat API via `requests` to generate a content strategy.
    Returns the parsed JSON strategy.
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
        "temperature": 0.3,
        "messages": [
            {"role": "system", "content": get_system_prompt()},
            {"role": "user",   "content": build_user_prompt(item)},
        ],
        "response_format": {"type": "json_object"}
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
            timeout=30,
        )
        response.raise_for_status()
    except requests.exceptions.HTTPError as e:
        try:
            msg = e.response.json().get("error", {}).get("message", e.response.text)
        except ValueError:
            msg = e.response.text
        raise RuntimeError(f"DeepSeek API error {e.response.status_code}: {msg}") from e
    except requests.exceptions.ConnectionError as e:
        raise RuntimeError(f"Network error: {e}") from e
    except requests.exceptions.Timeout:
        raise RuntimeError("Request timed out.") from None

    response_data = response.json()

    if verbose:
        usage = response_data.get("usage", {})
        print(
            f"[Token usage] prompt={usage.get('prompt_tokens', '?')}  "
            f"completion={usage.get('completion_tokens', '?')}  "
            f"total={usage.get('total_tokens', '?')}",
            file=sys.stderr,
        )

    content = response_data["choices"][0]["message"]["content"].strip()
    
    try:
        parsed = json.loads(content)
        return {
            "content_pillar": parsed.get("content_pillar", "AI News"),
            "angle": parsed.get("angle", "Default angle."),
            "suggested_tone": parsed.get("suggested_tone", "educational")
        }
    except json.JSONDecodeError:
        raise RuntimeError(f"Failed to parse JSON from model: {content}")


def strategize_all(items: List[dict], verbose: bool = False, dry_run: bool = False) -> List[dict]:
    """Applies content strategy to a list of items."""
    results = []
    for item in items:
        try:
            strategy = strategize_item(item, verbose=verbose)
            # Merge strategy fields into the original item
            updated_item = item.copy()
            updated_item.update(strategy)
            
            if not dry_run:
                topic_id = updated_item.get("topic_id")
                if not topic_id:
                    print(f"  ⚠️  Skipping DB write for item '{updated_item.get('title', '')[:30]}...': no topic_id", file=sys.stderr)
                else:
                    try:
                        db_utils.insert_content_strategy(
                            topic_id=topic_id,
                            content_pillar=strategy.get("content_pillar", ""),
                            angle=strategy.get("angle", ""),
                            suggested_tone=strategy.get("suggested_tone", "")
                        )
                    except Exception as db_exc:
                        print(f"  ⚠️  DB write failed for item '{updated_item.get('title', '')[:30]}...': {db_exc}", file=sys.stderr)
            
            results.append(updated_item)
        except Exception as e:
            print(f"⚠️ Failed to strategize item '{item.get('title', '')[:30]}': {e}", file=sys.stderr)
            # Fallback strategy
            updated_item = item.copy()
            updated_item.update({
                "content_pillar": "AI News",
                "angle": "Failed to generate angle.",
                "suggested_tone": "educational"
            })
            results.append(updated_item)
    return results


# ---------------------------------------------------------------------------
# Test cases
# ---------------------------------------------------------------------------

TEST_CASES = [
    {
        "title": "OpenAI releases new fine-tuning API for enterprise clients",
        "summary": "The new API allows businesses to train custom models on proprietary data securely, ensuring no data leakage to public models.",
        "source": "OpenAI Blog",
        "url": "https://openai.com/blog",
        "score": 95,
        "reasoning": "Highly relevant for SMEs needing automation."
    },
    {
        "title": "Sam Altman discusses the future of AGI and startup ecosystems",
        "summary": "In a recent interview, Sam Altman shared his thoughts on how AGI will reshape founder opportunities over the next decade.",
        "source": "TechCrunch AI",
        "url": "https://techcrunch.com",
        "score": 80,
        "reasoning": "Great founder insight potential."
    },
    {
        "title": "How Acme Corp reduced hiring time by 40% using AI workflows",
        "summary": "Acme Corp implemented an automated resume parsing and matching system, drastically cutting down manual HR processes.",
        "source": "Anthropic",
        "url": "https://anthropic.com/news",
        "score": 90,
        "reasoning": "Perfect case study for recruitment sector."
    },
    {
        "title": "New State of AI Report 2026: Trends and Predictions",
        "summary": "The annual report covers major breakthroughs in LLMs, open-source adoption, and regulatory challenges.",
        "source": "TechCrunch AI",
        "url": "https://techcrunch.com",
        "score": 75,
        "reasoning": "Good general AI news for education."
    },
    {
        "title": "Local Bakery completely automates inventory with simple ChatGPT script",
        "summary": "A small business owner wrote a 50-line python script using ChatGPT to automatically reorder supplies based on sales data.",
        "source": "GitHub Trending",
        "url": "https://github.com",
        "score": 88,
        "reasoning": "Strong, relatable SME automation use case."
    }
]


def run_tests(verbose: bool = False) -> None:
    """Runs tests and prints results."""
    print("=" * 70)
    print("  ADVAITA CONTENT STRATEGY AGENT — TEST SUITE (DeepSeek)")
    print("=" * 70)

    for i, item in enumerate(TEST_CASES, 1):
        print(f"\n[{i}/5] {item['title']}")
        try:
            strategy = strategize_item(item, verbose=verbose)
            print(f"  Pillar: {strategy.get('content_pillar')}")
            print(f"  Tone:   {strategy.get('suggested_tone')}")
            print(f"  Angle:  {strategy.get('angle')}")
        except Exception as e:
            print(f"  ❌ FAILED: {e}")

    print("\n" + "=" * 70)
    print("  Tests complete.")
    print("=" * 70 + "\n")


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generates content strategies (pillar, tone, angle) for news items."
    )
    parser.add_argument("--input", type=str, help="Path to input JSON file (relevance_agent output).")
    parser.add_argument("--run-tests", action="store_true", help="Run hardcoded test cases.")
    parser.add_argument("--verbose", action="store_true", help="Print token usage.")
    parser.add_argument("--dry-run", action="store_true", help="Skip database writes.")

    args = parser.parse_args()

    if args.run_tests:
        run_tests(verbose=args.verbose)
        return

    if not args.input:
        parser.error("--input is required (unless using --run-tests).")

    with open(args.input, "r", encoding="utf-8") as f:
        items = json.load(f)

    print(f"Strategizing {len(items)} items...", file=sys.stderr)
    strategized_items = strategize_all(items, verbose=args.verbose, dry_run=args.dry_run)

    # Output to stdout
    print(json.dumps(strategized_items, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
