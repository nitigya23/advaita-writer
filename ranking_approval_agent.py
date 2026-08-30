"""
ranking_approval_agent.py
-------------------------
Produces the final, human-ready daily report for Advaita's LinkedIn content pipeline.
Re-ranks validated drafts to ensure pillar diversity and formats them into a clean Markdown report.

Usage:
    python ranking_approval_agent.py --input data/daily_drafts_VALIDATED_YYYY-MM-DD.json
    python ranking_approval_agent.py --run-tests
"""

import os
import sys
import json
import argparse
from datetime import datetime
from collections import Counter
from typing import List, Dict

if sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')


def rerank_drafts(drafts: List[Dict]) -> List[Dict]:
    """
    Re-ranks drafts based on original score (70% weight) and a pillar-diversity penalty.
    """
    # Create a working copy of drafts and calculate base score
    working_drafts = []
    for d in drafts:
        wd = d.copy()
        # Ensure we have a score and pillar
        score = float(wd.get("score", 0))
        wd["base_score"] = score * 0.7
        wd["pillar"] = wd.get("content_pillar", "Uncategorized")
        working_drafts.append(wd)

    final_ranking = []
    seen_pillars = Counter()
    
    # Dynamic selection: greedily pick the best next item
    # Penalize items whose pillar has already been selected multiple times
    DIVERSITY_PENALTY = 15.0  # Points to deduct per previous occurrence
    
    while working_drafts:
        best_idx = -1
        best_adjusted_score = -9999.0
        
        for i, draft in enumerate(working_drafts):
            pillar = draft["pillar"]
            penalty = seen_pillars[pillar] * DIVERSITY_PENALTY
            adjusted_score = draft["base_score"] - penalty
            
            if adjusted_score > best_adjusted_score:
                best_adjusted_score = adjusted_score
                best_idx = i
                
        # Move the best item to final ranking
        selected = working_drafts.pop(best_idx)
        seen_pillars[selected["pillar"]] += 1
        
        # Keep track of the final combined score for transparency
        selected["final_score"] = best_adjusted_score
        final_ranking.append(selected)
        
    # Update rank numbers 1 to N
    for i, draft in enumerate(final_ranking, 1):
        draft["final_rank"] = i
        
    return final_ranking


def generate_markdown_report(drafts: List[Dict], date_str: str) -> str:
    """Generates the Markdown content for the daily report."""
    if not drafts:
        return "# Advaita Daily Content Report\n\nNo drafts approved for today.\n"

    # Count pillars
    pillars = Counter([d.get("content_pillar", "Uncategorized") for d in drafts])
    pillar_breakdown = ", ".join(f"{count} {pillar}" for pillar, count in pillars.most_common())
    
    lines = []
    lines.append(f"# Advaita Daily Content Report ({date_str})")
    lines.append("")
    lines.append(f"**Total Items:** {len(drafts)}")
    lines.append(f"**Pillar Breakdown:** {pillar_breakdown}")
    lines.append("\n---\n")
    
    for draft in drafts:
        rank = draft.get("final_rank", 0)
        score = draft.get("final_score", 0)
        title = draft.get("title", "Untitled")
        pillar = draft.get("content_pillar", "Uncategorized")
        
        # Get reasoning if available (from brand_check or original score)
        reasoning = "N/A"
        if "brand_check" in draft and "reasoning" in draft["brand_check"]:
            reasoning = draft["brand_check"]["reasoning"]
        elif "reasoning" in draft:
            reasoning = draft["reasoning"]
            
        url = draft.get("source_url", "")
        post_text = draft.get("post", "")
        
        lines.append(f"## #{rank} [{pillar}] {title}")
        lines.append(f"**Final Score:** {score:.1f} | **Source:** {url}")
        lines.append(f"**Relevance:** *{reasoning}*")
        lines.append("\n### Draft Post")
        lines.append("```text")
        lines.append(post_text.strip())
        lines.append("```")
        lines.append("\n---\n")
        
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Test cases
# ---------------------------------------------------------------------------

TEST_CASES = [
    {
        "rank": 1,
        "score": 95,
        "title": "OpenAI releases new fine-tuning API",
        "content_pillar": "AI News",
        "post": "Hook: OpenAI just dropped a massive update.\nInsight: ...\nWhy it matters: ...\nAdvaita perspective: ...\nCTA: Thoughts?",
        "brand_check": {"verdict": "PASS", "reasoning": "Clear and non-promotional."}
    },
    {
        "rank": 2,
        "score": 93,
        "title": "Anthropic's Claude 3.5 Sonnet beats GPT-4o",
        "content_pillar": "AI News",
        "post": "Hook: The AI leaderboard has a new king.\nInsight: ...\nWhy it matters: ...\nAdvaita perspective: ...\nCTA: Thoughts?",
        "brand_check": {"verdict": "PASS", "reasoning": "Highly relevant benchmark update."}
    },
    {
        "rank": 3,
        "score": 90,
        "title": "How a local bakery used AI to automate inventory",
        "content_pillar": "Case Study",
        "post": "Hook: Bread and bots.\nInsight: ...\nWhy it matters: ...\nAdvaita perspective: ...\nCTA: Thoughts?",
        "brand_check": {"verdict": "PASS", "reasoning": "Great real-world SME example."}
    },
    {
        "rank": 4,
        "score": 85,
        "title": "Sam Altman on AGI timelines",
        "content_pillar": "Founder Insight",
        "post": "Hook: AGI might be closer than we think.\nInsight: ...\nWhy it matters: ...\nAdvaita perspective: ...\nCTA: Thoughts?",
        "brand_check": {"verdict": "PASS", "reasoning": "Strong thought leadership."}
    }
]


def run_tests() -> None:
    print("=" * 70)
    print("  ADVAITA RANKING & APPROVAL AGENT — TEST SUITE")
    print("=" * 70)
    
    print("\n[Original Items (by original score)]")
    for d in TEST_CASES:
        print(f"  Score: {d['score']:<3} | Pillar: {d['content_pillar']:<15} | {d['title']}")
        
    reranked = rerank_drafts(TEST_CASES)
    
    print("\n[Re-ranked Items (with diversity penalty applied)]")
    for d in reranked:
        print(f"  #{d['final_rank']} | Final Score: {d['final_score']:5.1f} | Pillar: {d['pillar']:<15} | {d['title']}")
        
    print("\n[Generated Markdown Report Preview]")
    report = generate_markdown_report(reranked, "2026-07-09")
    print("-" * 50)
    print(report)
    print("-" * 50)
    
    print("\n  ✅ Tests complete.\n")


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Re-ranks validated drafts and generates the final daily Markdown report."
    )
    parser.add_argument("--input", type=str, help="Path to input JSON file (e.g. daily_drafts_VALIDATED_*.json).")
    parser.add_argument("--run-tests", action="store_true", help="Run hardcoded test cases.")
    args = parser.parse_args()

    if args.run_tests:
        run_tests()
        return

    if not args.input:
        parser.error("--input is required (unless using --run-tests).")

    try:
        with open(args.input, "r", encoding="utf-8") as f:
            drafts = json.load(f)
    except FileNotFoundError:
        print(f"ERROR: File not found: {args.input}", file=sys.stderr)
        sys.exit(1)

    print(f"Loaded {len(drafts)} drafts for final ranking...", file=sys.stderr)
    
    reranked_drafts = rerank_drafts(drafts)
    
    # Extract date from filename if possible, else use today
    today_str = datetime.now().strftime("%Y-%m-%d")
    if "VALIDATED_" in args.input:
        try:
            date_part = args.input.split("VALIDATED_")[1].replace(".json", "")
            if len(date_part) == 10:  # simplistic check for YYYY-MM-DD
                today_str = date_part
        except IndexError:
            pass

    report_content = generate_markdown_report(reranked_drafts, today_str)
    
    os.makedirs("reports", exist_ok=True)
    report_file = f"reports/daily_report_{today_str}.md"
    
    with open(report_file, "w", encoding="utf-8") as f:
        f.write(report_content)
        
    print(f"✅ Generated final daily report: {report_file}")


if __name__ == "__main__":
    main()
