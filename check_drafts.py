import json, os, db_utils

posted = set()
if os.path.exists('published_history.json'):
    try:
        with open('published_history.json', 'r') as f:
            posted = set(json.load(f))
    except Exception:
        pass

print("Currently Posted Draft IDs:", sorted(list(posted)))

try:
    conn = db_utils.get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT d.draft_id, t.title, t.summary, d.post_text 
        FROM drafts d 
        JOIN topics t ON d.topic_id = t.topic_id 
        ORDER BY d.draft_id ASC;
    """)
    rows = cur.fetchall()
    print(f"Total Drafts in Database: {len(rows)}")
    for r in rows:
        status = "PUBLISHED" if r[0] in posted else "UNPOSTED / READY"
        print(f"  - Draft #{r[0]}: '{r[1]}' [{status}]")
    conn.close()
except Exception as e:
    print("DB Query error:", e)
