"""
generate_top10_demo_showcase.py
-------------------------------
Fetches top 10 approved drafts from PostgreSQL, formats their text using our Masterclass Narrative Style,
generates 10 distinct LinkedIn Hero-Statement Graphics across 10 creative colors,
and outputs a JSON report with image paths and post texts.
"""

import os
import json
import shutil
import db_utils
import hero_statement_generator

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

    output_dir = "generated_images"
    os.makedirs(output_dir, exist_ok=True)
    
    art_dir = r"C:\Users\DELL\.gemini\antigravity\brain\4bfd1309-6272-48ea-a9ad-29f049789c81"

    # 10 distinct creative templates: A, I, T, S, V, X, G, E, D, C
    templates = ["A", "I", "T", "S", "V", "X", "G", "E", "D", "C"]
    
    top10_results = []
    print("========================================================")
    print(" GENERATING TOP 10 MASTERCLASS DEMO POSTS & HERO GRAPHICS")
    print("========================================================\n")

    for idx, row in enumerate(rows):
        draft_id, title, raw_text, summary = row
        tmpl = templates[idx % len(templates)]
        
        # Clean text of any hyphens or em-dashes
        clean_text = raw_text.replace("—", " ").replace("–", " ").replace("- ", " ")
        
        img_path = hero_statement_generator.generate_hero_statement_graphic(
            draft_id=idx + 500,
            title=title,
            summary=summary,
            post_text=clean_text,
            output_dir=output_dir,
            force_template=tmpl
        )
        
        # Copy to artifacts for reliable visual rendering
        art_path = os.path.join(art_dir, f"demo_post_{idx+1}.png")
        shutil.copy(img_path, art_path)
        
        top10_results.append({
            "num": idx + 1,
            "draft_id": draft_id,
            "title": title,
            "summary": summary,
            "post_text": clean_text,
            "template": tmpl,
            "img_path": art_path
        })
        print(f"[{idx+1}/10] Draft #{draft_id} ({tmpl}) -> {art_path}")

    with open("data/top10_demo_posts.json", "w", encoding="utf-8") as f:
        json.dump(top10_results, f, indent=2)

    print("\nAll 10 Masterclass Demo Posts & Hero Graphics generated successfully!")

if __name__ == "__main__":
    main()
