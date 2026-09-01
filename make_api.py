"""
make_api.py
-----------
Webhook Payload Delivery Engine for 24/7 Autonomous LinkedIn Posting.
Supports sending Multi-Page PDF Document Carousels and Single Image Assets.
"""

import os
import sys
import requests
from datetime import datetime
from dotenv import load_dotenv

import db_utils

# Load environment variables
load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"), override=True)

def post_to_make(post_text: str, image_path: str = None, draft_id: int = None, is_manual: bool = False, comment_text: str = None) -> bool:
    """
    Sends post text, PDF Document Carousel / image asset, and starter comment booster to Make.com Webhook.
    """
    if not is_manual:
        if not db_utils.acquire_daily_publish_lock(draft_id):
            print(f"🛑 [ATOMIC GUARANTEE] A post has ALREADY been published to LinkedIn today ({datetime.now().strftime('%Y-%m-%d')}). Automated webhook execution permanently blocked.", file=sys.stderr)
            return False
    else:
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
            filename = os.path.basename(image_path)
            content_type = "application/pdf" if image_path.lower().endswith(".pdf") else "image/png"
            files["image"] = (filename, open(image_path, "rb"), content_type)
            
        response = requests.post(webhook_url, data=data, files=files if files else None)
        response.raise_for_status()
        return True
    finally:
        if "image" in files:
            files["image"][1].close()
