import os
import sys
import requests
from datetime import datetime
from dotenv import load_dotenv

import db_utils

# Load environment variables (force override to get newest values without restart)
load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"), override=True)

def post_to_make(post_text: str, image_path: str = None, draft_id: int = None, is_manual: bool = False, comment_text: str = None) -> bool:
    """
    Sends the post text, optional image, and optional first-comment booster to a Make.com Custom Webhook.
    
    Parameters:
      - is_manual = False (Automated Scheduler): Enforces ATOMIC DATABASE LOCK (max 1 post/day).
      - is_manual = True  (Human Dashboard Click): Bypasses daily lock so user can post manually on demand.
    """
    if not is_manual:
        # Automated schedule lock check
        if not db_utils.acquire_daily_publish_lock(draft_id):
            print(f"🛑 [ATOMIC GUARANTEE] A post has ALREADY been published to LinkedIn today ({datetime.now().strftime('%Y-%m-%d')}). Automated webhook execution permanently blocked.", file=sys.stderr)
            return False
    else:
        # Manual human override: lock date in DB for record-keeping
        db_utils.acquire_daily_publish_lock(draft_id)

    webhook_url = os.environ.get("MAKE_WEBHOOK_URL")
    if not webhook_url or webhook_url == "YOUR_MAKE_WEBHOOK_URL":
        raise EnvironmentError("MAKE_WEBHOOK_URL is missing or invalid in .env")
        
    data = {"text": post_text}
    if comment_text:
        data["comment_text"] = comment_text
    files = {}
    
    try:
        if image_path and os.path.exists(image_path):
            files["image"] = (os.path.basename(image_path), open(image_path, "rb"))
            
        response = requests.post(webhook_url, data=data, files=files if files else None)
        response.raise_for_status()
        return True
    finally:
        if "image" in files:
            files["image"][1].close()
