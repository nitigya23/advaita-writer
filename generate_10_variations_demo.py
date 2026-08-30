"""
generate_10_variations_demo.py
------------------------------
Generates 10 distinct statement quote-cards using 10 approved drafts from PostgreSQL,
showcasing the full visual capacity: color rotations, accent line styles, alignment shifts,
and spotlight vignette effects.
"""

import os
import db_utils
import statement_card_generator

def main():
    conn = db_utils.get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT d.draft_id, t.title, d.post_text, t.summary 
        FROM drafts d 
        JOIN topics t ON d.topic_id = t.topic_id 
        WHERE d.status = 'approved' 
        ORDER BY d.draft_id DESC 
        LIMIT 10;
    """)
    rows = cur.fetchall()
    conn.close()

    output_dir = "demo_cards_showcase"
    os.makedirs(output_dir, exist_ok=True)

    print("========================================================")
    print(" GENERATING 10 DISTINCT SHOWCASE CARDS")
    print("========================================================\n")

    for idx, row in enumerate(rows):
        draft_id, title, post_text, summary = row
        synthetic_id = idx + 100
        path = statement_card_generator.generate_statement_quote_card(
            synthetic_id,
            title,
            summary,
            post_text,
            output_dir=output_dir
        )
        print(f"Generated Card #{idx+1}: {path}")

    print("\nAll 10 showcase demo cards generated successfully!")

if __name__ == "__main__":
    main()
