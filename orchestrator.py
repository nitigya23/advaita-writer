"""
orchestrator.py
---------------
6. Automates the Advaita content pipeline by chaining six agents:
1. discovery_agent.py (finds daily news items)
2. relevance_agent.py (scores items for brand fit using DeepSeek)
3. content_strategy_agent.py (assigns content pillar, angle, and tone)
4. writer_agent.py    (writes LinkedIn drafts for the top 5 using DeepSeek)
5. brand_alignment_agent.py (validates drafts before human review)
6. ranking_approval_agent.py (re-ranks validated drafts and generates report)

Usage:
    python orchestrator.py
    python orchestrator.py --dry-run
    
Requirements:
    Requires the three existing scripts in the same directory and 
    valid DEEPSEEK_API_KEY in .env.
"""

import os
import sys
import json
import argparse
import textwrap
from datetime import datetime

# Import the existing agents
try:
    import discovery_agent
    import relevance_agent
    import content_strategy_agent
    import writer_agent
    import brand_alignment_agent
    import ranking_approval_agent
except ImportError as e:
    print(f"ERROR: Failed to import an agent module: {e}")
    print("Ensure orchestrator.py is in the same directory as the other agent scripts.")
    sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        prog="orchestrator.py",
        description="Run the full Advaita content discovery, scoring, and writing pipeline.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=textwrap.dedent("""\
            Examples:
              python orchestrator.py
              python orchestrator.py --dry-run
        """),
    )
    parser.add_argument("--dry-run", action="store_true",
                        help="Run discovery and scoring only (skip drafting).")
    parser.add_argument("--auto-publish", action="store_true",
                        help="Automatically publish the #1 ranked draft to LinkedIn via Make.com.")
    args = parser.parse_args()

    separator = "=" * 72
    print(f"\n{separator}")
    print("  ADVAITA PIPELINE ORCHESTRATOR")
    print(separator)

    # ---------------------------------------------------------
    # STEP 1: DISCOVERY
    # ---------------------------------------------------------
    print("\n[Step 1/6] Collecting daily items via discovery_agent...", file=sys.stderr)
    
    unique_items = discovery_agent.run_collection()
    
    if not unique_items:
        print("  ⚠️  No items collected. Aborting pipeline.")
        sys.exit(0)

    # Build a lookup map to preserve URLs, because relevance_agent's 
    # explicit TypedDict parsing drops any keys it doesn't know about.
    url_lookup = {item["title"]: item.get("url", "") for item in unique_items}

    # ---------------------------------------------------------
    # STEP 2: RELEVANCE SCORING
    # ---------------------------------------------------------
    print("\n[Step 2/6] Scoring items for brand relevance via relevance_agent...", file=sys.stderr)
    
    try:
        # Score and filter (this returns the top 30%, max 30)
        scored_items = relevance_agent.score_and_filter(unique_items, verbose=False)
    except Exception as e:
        print(f"\nERROR during scoring phase: {e}", file=sys.stderr)
        sys.exit(1)
        
    if not scored_items:
        print("  ⚠️  No scored items returned. Aborting pipeline.")
        sys.exit(0)

    # We only want the top 5 for writing drafts
    top_5 = scored_items[:5]
    print(f"  Scoring complete. Identified top {len(top_5)} highest-scored items.")

    # ---------------------------------------------------------
    # STEP 3: CONTENT STRATEGY
    # ---------------------------------------------------------
    print(f"\n[Step 3/6] Assigning content strategy for top {len(top_5)} items via content_strategy_agent...", file=sys.stderr)
    
    strategized_items = content_strategy_agent.strategize_all(top_5, verbose=False, dry_run=args.dry_run)

    if args.dry_run:
        print("\n  [--dry-run active] Stopping pipeline before drafting phase.")
        print(f"\n{separator}")
        print("  TOP 5 PREVIEW (WITH STRATEGY)")
        print(separator)
        for i, item in enumerate(strategized_items, 1):
            print(f"  #{i} [{item['score']:5.1f}] [{item.get('content_pillar', 'None')}] {item['title']}")
            print(f"     Angle: {item.get('angle', 'None')}")
            print(f"     Tone:  {item.get('suggested_tone', 'None')}")
        print(f"{separator}\n")
        return

    # ---------------------------------------------------------
    # STEP 4: DRAFTING
    # ---------------------------------------------------------
    print(f"\n[Step 4/6] Generating LinkedIn drafts for top {len(strategized_items)} items via writer_agent...", file=sys.stderr)
    
    drafts_data = []
    
    for rank, item in enumerate(strategized_items, 1):
        headline = item["title"]
        summary = item["summary"]
        source_url = url_lookup.get(headline, "")
        pillar = item.get("content_pillar")
        angle = item.get("angle")
        tone = item.get("suggested_tone")
        
        print(f"  Drafting #{rank}: {headline[:50]}...", file=sys.stderr)
        
        news_input = {
            "headline": headline,
            "summary": summary,
            "source_url": source_url
        }
        if pillar: news_input["content_pillar"] = pillar
        if angle: news_input["angle"] = angle
        if tone: news_input["suggested_tone"] = tone
        if "topic_id" in item: news_input["topic_id"] = item["topic_id"]
        
        try:
            result = writer_agent.generate_linkedin_post(news_input, verbose=False)
            post_text = result["post_text"]
            draft_id = result["draft_id"]
            
            drafts_data.append({
                "rank": rank,
                "score": item["score"],
                "title": headline,
                "summary": summary,
                "source_url": source_url,
                "content_pillar": pillar,
                "angle": angle,
                "post": post_text,
                "topic_id": item.get("topic_id"),
                "draft_id": draft_id
            })
        except Exception as e:
            print(f"  ⚠️  Warning: Failed to generate draft #{rank} - {e}", file=sys.stderr)
            continue

    if not drafts_data:
        print("\n  ⚠️  All drafting attempts failed. Nothing to save.")
        sys.exit(1)

    # ---------------------------------------------------------
    # STEP 5: BRAND VALIDATION
    # ---------------------------------------------------------
    print(f"\n[Step 5/6] Validating {len(drafts_data)} drafts via brand_alignment_agent...", file=sys.stderr)
    
    passed_drafts = []
    rejected_drafts = []
    
    for draft in drafts_data:
        rank = draft["rank"]
        print(f"  Validating draft #{rank}: {draft['title'][:50]}...", file=sys.stderr)
        
        try:
            validated = brand_alignment_agent.validate_draft(draft, verbose=False)
            verdict = validated.get("brand_check", {}).get("verdict", "ERROR")
            if verdict == "PASS":
                passed_drafts.append(validated)
            else:
                rejected_drafts.append(validated)
        except Exception as e:
            print(f"  ⚠️  Warning: Failed to validate draft #{rank} - {e}", file=sys.stderr)
            continue
            
    # ---------------------------------------------------------
    # STEP 6: RANKING & REPORTING
    # ---------------------------------------------------------
    print(f"\n[Step 6/6] Generating final daily report via ranking_approval_agent...", file=sys.stderr)
    
    os.makedirs("data", exist_ok=True)
    today_str = datetime.now().strftime("%Y-%m-%d")
    out_file = f"data/daily_drafts_VALIDATED_{today_str}.json"
    
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(passed_drafts, f, indent=2, ensure_ascii=False)
        
    reranked_drafts = ranking_approval_agent.rerank_drafts(passed_drafts)
    report_content = ranking_approval_agent.generate_markdown_report(reranked_drafts, today_str)
    
    os.makedirs("reports", exist_ok=True)
    report_file = f"reports/daily_report_{today_str}.md"
    
    with open(report_file, "w", encoding="utf-8") as f:
        f.write(report_content)

    # Print human readable summary
    print(f"\n{separator}")
    print("  FINAL LINKEDIN DRAFTS SUMMARY")
    print(separator)
    
    print("\n  ✅ APPROVED FOR REVIEW")
    if not reranked_drafts:
        print("     (None)")
    else:
        for draft in reranked_drafts:
            hook_line = "No Hook found"
            for line in draft.get("post", "").splitlines():
                if line.startswith("Hook:"):
                    hook_line = line
                    break
            pillar_tag = f"[{draft.get('content_pillar', 'Uncategorized')}]"
            print(f"\n     #{draft['final_rank']} | Final Score: {draft['final_score']:5.1f} | {pillar_tag} {draft['title']}")
            print(f"     {hook_line}")
            
    print("\n  ❌ REJECTED — NOT SHOWN TO HUMAN")
    if not rejected_drafts:
        print("     (None)")
    else:
        for draft in rejected_drafts:
            reason = draft.get("brand_check", {}).get("reasoning", "No reasoning provided")
            print(f"\n     #{draft['rank']} | {draft['title']}")
            print(f"     Reason: {reason}")
            
    print(f"\n{separator}")
    print(f"  💾 Saved full text of {len(passed_drafts)} PASS drafts to: {out_file}")
    print(f"  📄 Generated final report: {report_file}")
    print(f"{separator}\n")

    if args.auto_publish and reranked_drafts:
        print(f"\n{separator}")
        print("  AUTO-PUBLISHING #1 DRAFT (3:00 PM SCHEDULE)")
        print(separator)
        
        top_draft = reranked_drafts[0]
        draft_id = top_draft.get("draft_id")
        post_text = top_draft.get("post")
        title = top_draft.get("title")
        summary = top_draft.get("summary", "")
        
        if not draft_id or not post_text:
            print("  ⚠️ Error: Missing draft_id or post_text in top draft.")
        else:
            print(f"  Generating visual for Draft #{draft_id}...")
            import diagram_generator
            import make_api
            import db_utils
            
            try:
                # Update status to approved in DB
                conn = db_utils.get_connection()
                with conn.cursor() as cur:
                    cur.execute("UPDATE drafts SET status = 'approved' WHERE draft_id = %s", (draft_id,))
                conn.commit()
                conn.close()

                # Generate clean Dark Glassmorphism AI visual card
                img_path = diagram_generator.generate_gist_poster(draft_id, summary, title, post_text)
                
                print(f"  Pushing to LinkedIn via Make.com (Image: {img_path})...")
                published_ok = make_api.post_to_make(post_text=post_text, image_path=img_path if os.path.exists(img_path) else None, draft_id=draft_id)
                
                if published_ok:
                    db_utils.insert_published_post(draft_id, post_text, "Auto-published by Orchestrator")
                    print(f"  ✅ Successfully auto-published Draft #{draft_id} for today!")
                else:
                    print("  🛑 Auto-publish skipped: Today's 1-post quota has already been fulfilled.")
            except Exception as e:
                print(f"  ❌ Auto-publish failed: {e}")


if __name__ == "__main__":
    main()
