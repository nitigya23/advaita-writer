"""
review_agent.py
---------------
CLI review tool for Advaita's LinkedIn pipeline.
Queries the database for unreviewed drafts that passed brand alignment,
and allows a human to Approve, Reject, Edit, or Skip each one.

Usage:
    python review_agent.py
    python review_agent.py --dry-run
"""

import os
import sys
import argparse
import subprocess
import tempfile
import textwrap

import db_utils

if sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

def get_pending_drafts(conn):
    """
    Retrieves drafts that passed brand checks and have no approval record.
    """
    query = """
        SELECT 
            d.draft_id,
            d.topic_id,
            d.post_text,
            d.version,
            t.title,
            bc.reasoning as brand_reasoning,
            rs.final_score as relevance_score
        FROM drafts d
        JOIN brand_checks bc ON d.draft_id = bc.draft_id
        JOIN topics t ON d.topic_id = t.topic_id
        LEFT JOIN relevance_scores rs ON t.topic_id = rs.topic_id
        LEFT JOIN approvals a ON d.draft_id = a.draft_id
        WHERE bc.verdict = 'PASS' 
          AND a.draft_id IS NULL
        ORDER BY rs.final_score DESC NULLS LAST;
    """
    with conn.cursor() as cur:
        cur.execute(query)
        columns = [desc[0] for desc in cur.description]
        return [dict(zip(columns, row)) for row in cur.fetchall()]


def main():
    parser = argparse.ArgumentParser(description="Human review tool for Advaita drafts.")
    parser.add_argument("--dry-run", action="store_true", help="Don't write anything to the database.")
    args = parser.parse_args()

    try:
        conn = db_utils.get_connection()
    except Exception as e:
        print(f"Failed to connect to database: {e}", file=sys.stderr)
        return

    try:
        drafts = get_pending_drafts(conn)
    except Exception as e:
        print(f"Failed to query pending drafts: {e}", file=sys.stderr)
        conn.close()
        return

    if not drafts:
        print("\n🎉 No drafts pending review! You're all caught up.\n")
        conn.close()
        return

    print(f"\nFound {len(drafts)} drafts pending review.")
    
    separator = "=" * 72
    
    for i, draft in enumerate(drafts, 1):
        draft_id = draft["draft_id"]
        title = draft["title"]
        post_text = draft["post_text"]
        version = draft["version"]
        topic_id = draft["topic_id"]
        
        print(f"\n{separator}")
        print(f"  REVIEW DRAFT [{i}/{len(drafts)}] | Draft ID: {draft_id} | Version: {version}")
        print(separator)
        print(f"  Topic: {title}")
        
        rel_score = draft.get("relevance_score")
        if rel_score is not None:
            print(f"  Relevance Score: {rel_score:.1f}")
            
        print(f"  Brand Check: PASS ({draft.get('brand_reasoning', 'N/A')})")
        print("\n  --- POST TEXT ---")
        for line in post_text.splitlines():
            print(f"  {line}")
        print("  -----------------\n")

        while True:
            choice = input("Action [A]pprove, [R]eject, [E]dit, [S]kip: ").strip().upper()
            if choice in ['A', 'R', 'E', 'S']:
                break
            print("Invalid choice. Please enter A, R, E, or S.")

        if choice == 'S':
            print("Skipped.")
            continue
            
        reviewer_name = input("Reviewer name (default: user): ").strip()
        if not reviewer_name:
            reviewer_name = "user"

        if choice == 'A':
            if args.dry_run:
                print(f"[DRY-RUN] Would insert approval for draft {draft_id} as 'approved'.")
            else:
                try:
                    db_utils.insert_approval(draft_id, status="approved", approved_by=reviewer_name)
                    print(f"✅ Draft {draft_id} approved.")
                except Exception as e:
                    print(f"❌ Failed to approve draft: {e}")

        elif choice == 'R':
            while True:
                reason = input("Reason for rejection: ").strip()
                if reason:
                    break
                print("Reason is required for rejection.")
                
            if args.dry_run:
                print(f"[DRY-RUN] Would insert approval for draft {draft_id} as 'rejected' (Reason: '{reason}').")
            else:
                try:
                    db_utils.insert_approval(draft_id, status="rejected", reason=reason, approved_by=reviewer_name)
                    print(f"🚫 Draft {draft_id} rejected.")
                except Exception as e:
                    print(f"❌ Failed to reject draft: {e}")

        elif choice == 'E':
            # Use Notepad for editing
            with tempfile.NamedTemporaryFile(mode='w+', delete=False, suffix=".txt", encoding='utf-8') as tmp:
                tmp.write(post_text)
                tmp_path = tmp.name
                
            print("Opening Notepad. Save and close Notepad when finished editing...")
            subprocess.run(['notepad.exe', tmp_path])
            
            with open(tmp_path, 'r', encoding='utf-8') as f:
                edited_text = f.read().strip()
                
            os.remove(tmp_path)
            
            if edited_text == post_text.strip():
                print("No changes made. Treating as regular approval.")
                if args.dry_run:
                    print(f"[DRY-RUN] Would insert approval for draft {draft_id} as 'approved'.")
                else:
                    try:
                        db_utils.insert_approval(draft_id, status="approved", approved_by=reviewer_name)
                        print(f"✅ Draft {draft_id} approved without edits.")
                    except Exception as e:
                        print(f"❌ Failed to approve draft: {e}")
                continue
                
            new_version = version + 1
            reason = f"Edited version of draft {draft_id}"
            
            if args.dry_run:
                print(f"[DRY-RUN] Would insert NEW draft for topic {topic_id} (version {new_version}, parent {draft_id}).")
                print(f"[DRY-RUN] Would insert approval for new draft {new_version} as 'approved' (Reason: '{reason}').")
                print(f"[DRY-RUN] Would insert approval for original draft {draft_id} as 'superseded'.")
            else:
                try:
                    new_draft_id = db_utils.insert_draft(
                        topic_id=topic_id,
                        post_text=edited_text,
                        version=new_version,
                        parent_draft_id=draft_id
                    )
                    db_utils.insert_approval(new_draft_id, status="approved", reason=reason, approved_by=reviewer_name)
                    
                    superseded_reason = f"Edited and replaced by draft {new_draft_id}"
                    db_utils.insert_approval(draft_id, status="superseded", reason=superseded_reason, approved_by=reviewer_name)
                    
                    print(f"✅ Edit saved as new draft {new_draft_id} (v{new_version}) and approved.")
                except Exception as e:
                    print(f"❌ Failed to save edited draft: {e}")
                    
    conn.close()
    print(f"\n{separator}")
    print("  REVIEW SESSION COMPLETE")
    print(f"{separator}\n")

if __name__ == "__main__":
    main()
