import os
import time
from datetime import datetime
import psycopg2
from dotenv import load_dotenv

import db_utils
import make_api

# Load .env
load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"), override=True)

def check_scheduled_posts():
    print(f"[{datetime.now()}] Checking for scheduled posts...")
    conn = db_utils.get_connection()
    try:
        query = """
            SELECT s.schedule_id, s.draft_id, d.post_text
            FROM scheduled_posts s
            JOIN drafts d ON s.draft_id = d.draft_id
            WHERE s.status = 'pending' 
              AND s.scheduled_timestamp <= CURRENT_TIMESTAMP
        """
        with conn.cursor() as cur:
            cur.execute(query)
            due_posts = cur.fetchall()
            
            for post in due_posts:
                schedule_id = post[0]
                draft_id = post[1]
                post_text = post[2]
                
                print(f"[{datetime.now()}] Triggering scheduled post Draft #{draft_id}...")
                
                try:
                    image_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "generated_images", f"draft_{draft_id}.png")
                    
                    make_api.post_to_make(
                        post_text=post_text, 
                        image_path=image_path if os.path.exists(image_path) else None
                    )
                    
                    # Mark as posted
                    cur.execute("UPDATE scheduled_posts SET status = 'posted' WHERE schedule_id = %s", (schedule_id,))
                    db_utils.insert_published_post(draft_id, post_text, "Posted via Make.com Scheduler")
                    print(f"[{datetime.now()}] Successfully posted Draft #{draft_id}")
                    
                except Exception as e:
                    print(f"[{datetime.now()}] Error posting Draft #{draft_id}: {e}")
                    cur.execute("UPDATE scheduled_posts SET status = 'failed' WHERE schedule_id = %s", (schedule_id,))
            
            conn.commit()
    except Exception as e:
        print(f"[{datetime.now()}] DB Error in scheduler: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    print("Starting Advaita Background Scheduler. Press Ctrl+C to exit.")
    while True:
        check_scheduled_posts()
        time.sleep(60) # check every minute
