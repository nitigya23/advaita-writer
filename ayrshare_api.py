import os
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))

def get_headers(content_type=None):
    api_key = os.environ.get("AYRSHARE_API_KEY")
    if not api_key or api_key == "YOUR_AYRSHARE_API_KEY":
        raise EnvironmentError("AYRSHARE_API_KEY is missing or invalid in .env")
        
    headers = {"Authorization": f"Bearer {api_key}"}
    if content_type:
        headers["Content-Type"] = content_type
    return headers

def upload_media(filepath: str) -> str:
    """
    Uploads a local image file to Ayrshare's media gallery and returns the public URL.
    """
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Image not found at {filepath}")
        
    url = "https://api.ayrshare.com/api/media/upload"
    headers = get_headers() # Let requests handle multipart/form-data boundary
    
    with open(filepath, "rb") as f:
        files = {"file": (os.path.basename(filepath), f)}
        response = requests.post(url, headers=headers, files=files)
        
    if not response.ok:
        raise RuntimeError(f"Ayrshare media upload failed: {response.text}")
        
    data = response.json()
    return data.get("mediaUrl")

def post_to_linkedin(post_text: str, image_url: str = None) -> dict:
    """
    Publishes a post to LinkedIn via Ayrshare.
    """
    url = "https://api.ayrshare.com/api/post"
    headers = get_headers("application/json")
    
    payload = {
        "post": post_text,
        "platforms": ["linkedin"]
    }
    
    if image_url:
        payload["mediaUrls"] = [image_url]
        
    response = requests.post(url, headers=headers, json=payload)
    
    if not response.ok:
        raise RuntimeError(f"Ayrshare post failed: {response.text}")
        
    return response.json()
