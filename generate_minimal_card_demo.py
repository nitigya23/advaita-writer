"""
generate_minimal_card_demo.py
------------------------------
Generates 10 sleek, ultra-professional minimal typography slide cards (dark solid & rich gradient background,
bold crisp white headline, subtle organic gold accent wave, and structured subhead)
mimicking high-end executive LinkedIn carousel cards.
"""

import os
import re
import math
import requests
import db_utils
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ELEGANT_PALETTES = [
    {"name": "Deep Executive Navy & Warm Amber", "bg": (8, 20, 42), "accent": (245, 185, 45), "gradient": (16, 38, 75)},
    {"name": "Rich Crimson & Metallic Gold", "bg": (42, 10, 18), "accent": (238, 195, 80), "gradient": (75, 15, 28)},
    {"name": "Obsidian Emerald & Champagne", "bg": (10, 32, 22), "accent": (225, 198, 140), "gradient": (18, 52, 38)},
    {"name": "Midnight Charcoal & Electric Orange", "bg": (16, 18, 24), "accent": (255, 125, 40), "gradient": (32, 36, 48)},
    {"name": "Royal Indigo & Soft Rose Gold", "bg": (18, 16, 48), "accent": (242, 165, 165), "gradient": (36, 30, 80)},
    {"name": "Deep Teal & Sunset Yellow", "bg": (8, 34, 42), "accent": (252, 205, 55), "gradient": (16, 58, 70)},
    {"name": "Plum Violet & Copper Gold", "bg": (30, 12, 36), "accent": (232, 168, 92), "gradient": (54, 22, 64)},
    {"name": "Dark Slate & Cyan Highlight", "bg": (20, 26, 34), "accent": (55, 215, 242), "gradient": (36, 46, 60)},
    {"name": "Espresso Brown & Bright Gold", "bg": (32, 20, 14), "accent": (248, 195, 55), "gradient": (58, 36, 26)},
    {"name": "Classic Midnight & Canary Accent", "bg": (12, 14, 20), "accent": (255, 220, 0), "gradient": (26, 30, 42)}
]

def clean_text(text: str) -> str:
    if not text: return ""
    text = re.sub(r'https?://\S+', '', text)
    text = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def format_card_content_with_llm(title: str, summary: str) -> tuple[str, str]:
    """Uses DeepSeek to transform title + summary into punchy standalone headline & subhead."""
    api_key = os.environ.get("DEEPSEEK_API_KEY")
    if not api_key:
        return title[:30], summary[:80]
        
    url = "https://api.deepseek.com/chat/completions"
    headers = {"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"}
    
    prompt = (
        "You are an executive slide designer. Transform the topic into:\n"
        "1. HEADLINE: A punchy 3-5 word main claim (e.g., 'AI Has Nowhere To Plug In' or 'Google Removes AI Watermarks').\n"
        "2. SUBHEAD: A 10-18 word sharp takeaway explanation sentence.\n"
        "Return ONLY a JSON object with keys 'headline' and 'subhead'."
    )
    user = f"Title: {title}\nSummary: {summary}"
    
    try:
        r = requests.post(url, headers=headers, json={
            "model": "deepseek-chat",
            "messages": [{"role": "system", "content": prompt}, {"role": "user", "content": user}],
            "temperature": 0.5,
            "response_format": {"type": "json_object"}
        }, timeout=10)
        data = r.json()["choices"][0]["message"]["content"]
        res = json.loads(data)
        return res.get("headline", title), res.get("subhead", summary)
    except Exception as e:
        return title[:30], summary[:80]

def wrap_text_pixel_width(text: str, font, max_width: int) -> list[str]:
    words = text.split()
    if not words: return []
    dummy_img = Image.new('RGB', (1, 1))
    draw = ImageDraw.Draw(dummy_img)
    lines = []
    current_line = []
    for word in words:
        test_line = " ".join(current_line + [word])
        w = draw.textlength(test_line, font=font)
        if w <= max_width:
            current_line.append(word)
        else:
            if not current_line:
                lines.append(word)
                current_line = []
            else:
                lines.append(" ".join(current_line))
                current_line = [word]
    if current_line:
        lines.append(" ".join(current_line))
    return lines

def get_bold_font(size: int):
    paths = ["C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/arialbd.ttf", "fonts/Inter-Bold.ttf"]
    for p in paths:
        if os.path.exists(p): return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def get_regular_font(size: int):
    paths = ["C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/arial.ttf", "fonts/Inter-Regular.ttf"]
    for p in paths:
        if os.path.exists(p): return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def generate_minimal_executive_card(draft_id: int, title: str, summary: str, post_text: str, palette_idx: int, output_dir: str = "demo_cards") -> str:
    os.makedirs(output_dir, exist_ok=True)
    W, H = 1080, 1080
    palette = ELEGANT_PALETTES[palette_idx % len(ELEGANT_PALETTES)]
    
    # 1. Base Canvas with soft executive radial aura
    bg = Image.new("RGBA", (W, H), palette["bg"] + (255,))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    glow_draw = ImageDraw.Draw(glow)
    
    glow_draw.ellipse([W//2 - 500, H//2 - 500, W//2 + 500, H//2 + 500], fill=palette["gradient"] + (190,))
    glow = glow.filter(ImageFilter.GaussianBlur(160))
    img = Image.alpha_composite(bg, glow)
    draw = ImageDraw.Draw(img)
    
    # 2. Extract Crisp Headline & Subhead using DeepSeek LLM
    headline, subhead = format_card_content_with_llm(title, summary)
    headline = clean_text(headline)
    subhead = clean_text(subhead)
    
    font_headline = get_bold_font(92)
    font_subhead = get_regular_font(38)
    
    # 3. Layout Metrics
    usable_width = 860
    headline_lines = wrap_text_pixel_width(headline, font_headline, usable_width)[:3]
    subhead_lines = wrap_text_pixel_width(subhead, font_subhead, usable_width)[:3]
    
    line_h_head = 112
    line_h_sub = 54
    total_head_h = len(headline_lines) * line_h_head
    total_sub_h = len(subhead_lines) * line_h_sub
    
    total_content_h = total_head_h + 80 + total_sub_h
    start_y = (H - total_content_h) // 2
    
    # 4. Render Bold Headline
    curr_y = start_y
    for line in headline_lines:
        w = draw.textlength(line, font=font_headline)
        draw.text(((W - w) / 2, curr_y), line, font=font_headline, fill=(255, 255, 255))
        curr_y += line_h_head
        
    # 5. Render Organic Smooth Gold Accent Wave Line (Divider)
    wave_y = curr_y + 15
    wave_cx = W // 2
    wave_w = 280
    wave_amplitude = 14
    
    points = []
    for x_offset in range(-wave_w // 2, wave_w // 2 + 1, 2):
        norm_x = (x_offset / (wave_w / 2)) * math.pi
        y_offset = math.sin(norm_x) * wave_amplitude
        points.append((wave_cx + x_offset, wave_y + y_offset))
        
    draw.line(points, fill=palette["accent"] + (255,), width=7)
    
    # 6. Render Subtitle Takeaway
    curr_y = wave_y + 75
    for line in subhead_lines:
        w = draw.textlength(line, font=font_subhead)
        draw.text(((W - w) / 2, curr_y), line, font=font_subhead, fill=(215, 225, 240))
        curr_y += line_h_sub
        
    out_path = os.path.join(output_dir, f"demo_executive_card_{draft_id}_{palette_idx+1}.png")
    img.convert("RGB").save(out_path, quality=98)
    print(f"Generated Executive Card {palette_idx+1}/10: {out_path} ({palette['name']})")
    return out_path

def main():
    conn = db_utils.get_connection()
    cur = conn.cursor()
    cur.execute("SELECT d.draft_id, t.title, d.post_text, t.summary FROM drafts d JOIN topics t ON d.topic_id = t.topic_id WHERE d.status = 'approved' ORDER BY d.draft_id DESC LIMIT 10;")
    rows = cur.fetchall()
    conn.close()
    
    print("\n========================================================")
    print(" GENERATING 10 MINIMAL EXECUTIVE DEMO CARDS (WITH LLM)")
    print("========================================================\n")
    
    for idx, row in enumerate(rows):
        draft_id, title, post_text, summary = row
        generate_minimal_executive_card(draft_id, title, summary, post_text, idx)
        
    print("\nAll 10 executive cards generated successfully!")

if __name__ == "__main__":
    main()
