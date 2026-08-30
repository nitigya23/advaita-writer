"""
hero_statement_generator.py
---------------------------
World-Class Tech Startup & Enterprise Executive Graphic Engine.
Implements the 4 premier visual design aesthetics of 2026:
1. STRIPE: Deep Navy (#0A2540) + Electric Indigo (#635BFF) + Cool Slate (#F6F9FC)
2. LINEAR: Obsidian Dark (#0D0E12) + IDE Card Frame (#16181F) + Neon Emerald (#00E599)
3. VERCEL: High-Contrast Crisp White (#FFFFFF) + Pitch Black (#000000) + Electric Cyan (#0070F3)
4. ANTHROPIC: Warm Editorial Cream (#FBF7F1) + Dark Espresso (#1F1D1A) + Terracotta Ochre (#CC5A37)
"""

import os
import re
import math
import json
import random
import requests
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from dotenv import load_dotenv

load_dotenv()


def clean_text(text: str) -> str:
    if not text: return ""
    text = re.sub(r'https?://\S+', '', text)
    text = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text


def extract_hero_content(title: str, summary: str, post_text: str) -> tuple[str, str, str, str]:
    api_key = os.environ.get("DEEPSEEK_API_KEY")
    if not api_key:
        words = clean_text(title).split()
        heading = " ".join(words[:7]) if words else "Why top AI teams abandon prompt engineering"
        subtext = clean_text(summary)[:110]
        return heading, subtext, "STRIPE", "- custom_api_wrappers() / + mcp_protocol_engine()"

    url = "https://api.deepseek.com/chat/completions"
    headers = {"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"}
    
    prompt = f"""
    You are a principal designer for Stripe, Linear, and Vercel.
    Convert this technical post into a high-impact LinkedIn visual card statement.
    Title: {title}
    Summary: {summary}
    Post Text: {post_text[:600]}
    
    Return ONLY a JSON object:
    {{
       "heading": "<5-8 words sharpest hook sentence-case>",
       "subtext": "<12-18 words crisp executive takeaway>",
       "detail": "<code diff or label, e.g. '- old_method() / + new_architecture()'>"
    }}
    """
    
    try:
        resp = requests.post(url, headers=headers, json={
            "model": "deepseek-chat",
            "messages": [{"role": "user", "content": prompt}],
            "response_format": {"type": "json_object"}
        }, timeout=8)
        data = resp.json()
        content = json.loads(data['choices'][0]['message']['content'])
        return content.get('heading', title[:45]), content.get('subtext', summary[:100]), "STRIPE", content.get('detail', "- custom_wrappers() / + state_machine_engine()")
    except Exception:
        return title[:50], summary[:100], "STRIPE", "- custom_wrappers() / + state_machine_engine()"


def wrap_text_pixel_width(text: str, font, max_width: int) -> list[str]:
    words = text.split()
    if not words: return []
    lines = []
    current_line = []
    dummy_img = Image.new("RGBA", (1, 1))
    draw = ImageDraw.Draw(dummy_img)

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


def get_font_by_path(path: str, size: int):
    if os.path.exists(path):
        try:
            return ImageFont.truetype(path, size)
        except Exception:
            pass
    fallbacks = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "C:/Windows/Fonts/segoeui.ttf",
        "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/consola.ttf"
    ]
    for f in fallbacks:
        if os.path.exists(f):
            try:
                return ImageFont.truetype(f, size)
            except Exception:
                continue
    return ImageFont.load_default()


# ==============================================================================
# 🎨 1. STRIPE AESTHETIC: Deep Navy + Electric Indigo Accent + Crisp Slate Card
# ==============================================================================
def render_stripe_theme(draw, W, H, y, detail_text: str):
    font_mono = get_font_by_path("C:/Windows/Fonts/consola.ttf", 21)
    box_w = 680
    header_h = 38
    content_h = 82
    box_h = header_h + content_h
    bx = (W - box_w) // 2

    # Outer Container Frame (Clean White fill, subtle indigo shadow stroke)
    draw.rounded_rectangle([bx, y, bx + box_w, y + box_h], radius=14, fill=(255, 255, 255), outline=(99, 91, 255), width=2)
    
    # Title bar (#F4F5F9 fill)
    draw.rounded_rectangle([bx, y, bx + box_w, y + header_h + 4], radius=14, fill=(244, 245, 249))
    draw.rectangle([bx, y + header_h - 4, bx + box_w, y + header_h + 4], fill=(244, 245, 249))
    draw.line([bx, y + header_h, bx + box_w, y + header_h], fill=(226, 230, 240), width=1)
    
    # Window controls
    draw.ellipse([bx + 16, y + 13, bx + 26, y + 23], fill=(255, 95, 86))
    draw.ellipse([bx + 34, y + 13, bx + 44, y + 23], fill=(255, 189, 46))
    draw.ellipse([bx + 52, y + 13, bx + 62, y + 23], fill=(39, 201, 63))
    
    line1 = "- custom_api_wrappers()"
    line2 = "+ mcp_protocol_engine()"
    if detail_text and "/" in detail_text:
        parts = detail_text.split("/")
        line1 = parts[0].strip()
        line2 = parts[1].strip()

    row_y1 = y + header_h + 6
    row_y2 = row_y1 + 36

    # Line 1: Soft red row
    draw.rectangle([bx + 2, row_y1, bx + box_w - 2, row_y1 + 32], fill=(254, 242, 242))
    draw.text((bx + 20, row_y1 + 5), line1[:44], font=font_mono, fill=(220, 38, 38))
    
    # Line 2: Soft green row
    draw.rectangle([bx + 2, row_y2, bx + box_w - 2, row_y2 + 32], fill=(240, 253, 244))
    draw.text((bx + 20, row_y2 + 5), line2[:44], font=font_mono, fill=(22, 163, 74))
    
    return box_h + 20


# ==============================================================================
# 🎨 2. LINEAR AESTHETIC: Obsidian Studio Dark + IDE Frame + Neon Emerald Accent
# ==============================================================================
def render_linear_theme(draw, W, H, y, detail_text: str):
    font_mono = get_font_by_path("C:/Windows/Fonts/consola.ttf", 21)
    box_w = 680
    header_h = 38
    content_h = 82
    box_h = header_h + content_h
    bx = (W - box_w) // 2

    # Outer Container Frame (#16181F fill, #2E323D stroke)
    draw.rounded_rectangle([bx, y, bx + box_w, y + box_h], radius=14, fill=(22, 24, 31), outline=(46, 50, 61), width=2)
    
    # Title bar (#1C1E26)
    draw.rounded_rectangle([bx, y, bx + box_w, y + header_h + 4], radius=14, fill=(28, 30, 38))
    draw.rectangle([bx, y + header_h - 4, bx + box_w, y + header_h + 4], fill=(28, 30, 38))
    draw.line([bx, y + header_h, bx + box_w, y + header_h], fill=(46, 50, 61), width=1)
    
    # Window controls
    draw.ellipse([bx + 16, y + 13, bx + 26, y + 23], fill=(255, 95, 86))
    draw.ellipse([bx + 34, y + 13, bx + 44, y + 23], fill=(255, 189, 46))
    draw.ellipse([bx + 52, y + 13, bx + 62, y + 23], fill=(0, 229, 153))
    
    line1 = "- custom_api_wrappers()"
    line2 = "+ mcp_protocol_engine()"
    if detail_text and "/" in detail_text:
        parts = detail_text.split("/")
        line1 = parts[0].strip()
        line2 = parts[1].strip()

    row_y1 = y + header_h + 6
    row_y2 = row_y1 + 36

    draw.rectangle([bx + 2, row_y1, bx + box_w - 2, row_y1 + 32], fill=(62, 26, 26))
    draw.text((bx + 20, row_y1 + 5), line1[:44], font=font_mono, fill=(240, 149, 149))
    
    draw.rectangle([bx + 2, row_y2, bx + box_w - 2, row_y2 + 32], fill=(10, 48, 32))
    draw.text((bx + 20, row_y2 + 5), line2[:44], font=font_mono, fill=(0, 229, 153))
    
    return box_h + 20


# ==============================================================================
# 🎨 3. VERCEL AESTHETIC: Ultra High-Contrast Pitch Black + Electric Cyan Accent
# ==============================================================================
def render_vercel_theme(draw, W, H, y, detail_text: str):
    font_mono = get_font_by_path("C:/Windows/Fonts/consola.ttf", 21)
    box_w = 680
    header_h = 38
    content_h = 82
    box_h = header_h + content_h
    bx = (W - box_w) // 2

    # Pure Black card container with Electric Cyan (#0070F3) stroke
    draw.rounded_rectangle([bx, y, bx + box_w, y + box_h], radius=12, fill=(0, 0, 0), outline=(0, 112, 243), width=2)
    
    # Title bar (#111111)
    draw.rounded_rectangle([bx, y, bx + box_w, y + header_h + 4], radius=12, fill=(17, 17, 17))
    draw.rectangle([bx, y + header_h - 4, bx + box_w, y + header_h + 4], fill=(17, 17, 17))
    
    # Controls
    draw.ellipse([bx + 16, y + 13, bx + 26, y + 23], fill=(255, 95, 86))
    draw.ellipse([bx + 34, y + 13, bx + 44, y + 23], fill=(255, 189, 46))
    draw.ellipse([bx + 52, y + 13, bx + 62, y + 23], fill=(0, 112, 243))
    
    line1 = "- custom_api_wrappers()"
    line2 = "+ mcp_protocol_engine()"
    if detail_text and "/" in detail_text:
        parts = detail_text.split("/")
        line1 = parts[0].strip()
        line2 = parts[1].strip()

    row_y1 = y + header_h + 6
    row_y2 = row_y1 + 36

    draw.rectangle([bx + 2, row_y1, bx + box_w - 2, row_y1 + 32], fill=(40, 15, 20))
    draw.text((bx + 20, row_y1 + 5), line1[:44], font=font_mono, fill=(255, 100, 120))
    
    draw.rectangle([bx + 2, row_y2, bx + box_w - 2, row_y2 + 32], fill=(0, 30, 60))
    draw.text((bx + 20, row_y2 + 5), line2[:44], font=font_mono, fill=(0, 223, 137))
    
    return box_h + 20


# ==============================================================================
# 🎨 4. ANTHROPIC AESTHETIC: Warm Editorial Cream + Terracotta Ochre Accent
# ==============================================================================
def render_anthropic_theme(draw, W, H, y, detail_text: str):
    font_mono = get_font_by_path("C:/Windows/Fonts/consola.ttf", 21)
    box_w = 680
    header_h = 38
    content_h = 82
    box_h = header_h + content_h
    bx = (W - box_w) // 2

    # Warm Editorial Cream card container (#F2ECE4 fill, #D9CFC4 stroke)
    draw.rounded_rectangle([bx, y, bx + box_w, y + box_h], radius=14, fill=(242, 236, 228), outline=(217, 207, 196), width=2)
    
    # Title bar (#E5DDCF)
    draw.rounded_rectangle([bx, y, bx + box_w, y + header_h + 4], radius=14, fill=(229, 221, 207))
    draw.rectangle([bx, y + header_h - 4, bx + box_w, y + header_h + 4], fill=(229, 221, 207))
    
    # Controls
    draw.ellipse([bx + 16, y + 13, bx + 26, y + 23], fill=(204, 90, 55))
    draw.ellipse([bx + 34, y + 13, bx + 44, y + 23], fill=(217, 160, 90))
    draw.ellipse([bx + 52, y + 13, bx + 62, y + 23], fill=(90, 140, 110))
    
    line1 = "- custom_api_wrappers()"
    line2 = "+ mcp_protocol_engine()"
    if detail_text and "/" in detail_text:
        parts = detail_text.split("/")
        line1 = parts[0].strip()
        line2 = parts[1].strip()

    row_y1 = y + header_h + 6
    row_y2 = row_y1 + 36

    draw.rectangle([bx + 2, row_y1, bx + box_w - 2, row_y1 + 32], fill=(248, 228, 224))
    draw.text((bx + 20, row_y1 + 5), line1[:44], font=font_mono, fill=(180, 50, 30))
    
    draw.rectangle([bx + 2, row_y2, bx + box_w - 2, row_y2 + 32], fill=(232, 244, 235))
    draw.text((bx + 20, row_y2 + 5), line2[:44], font=font_mono, fill=(35, 120, 65))
    
    return box_h + 20


def generate_hero_statement_graphic(
    draft_id: int,
    title: str,
    summary: str,
    post_text: str,
    output_dir: str = "generated_images",
    force_template: str = None
) -> str:
    os.makedirs(output_dir, exist_ok=True)
    W, H = 1080, 1080

    heading, subtext, template_choice, element_detail = extract_hero_content(title, summary, post_text)

    if force_template:
        template_choice = force_template.upper()

    # Systematic rotation across the 4 Premier World-Class Tech Brand Palettes:
    # 1. STRIPE (Deep Navy #0A2540 + Electric Indigo #635BFF + Off-White Slate)
    # 2. LINEAR (Obsidian Dark #0D0E12 + Neon Emerald #00E599)
    # 3. VERCEL (High-Contrast Crisp White #FFFFFF + Pitch Black + Electric Cyan)
    # 4. ANTHROPIC (Warm Editorial Cream #FBF7F1 + Terracotta Ochre #CC5A37)
    ROTATION_ORDER = ["STRIPE", "LINEAR", "VERCEL", "ANTHROPIC"]
    
    if not force_template or force_template.upper() not in ["STRIPE", "LINEAR", "VERCEL", "ANTHROPIC"]:
        template_choice = ROTATION_ORDER[draft_id % len(ROTATION_ORDER)]

    template_config = {
        "STRIPE": {
            "bg": (246, 249, 252), # Off-white slate
            "heading_color": (10, 37, 64), # Deep Navy
            "sub_color": (74, 85, 104), # Muted Slate
            "render": render_stripe_theme,
            "name": "Stripe Deep Navy & Electric Indigo"
        },
        "LINEAR": {
            "bg": (13, 14, 18), # Obsidian Studio Dark
            "heading_color": (255, 255, 255), # Crisp White
            "sub_color": (160, 165, 180), # Soft Muted Gray
            "render": render_linear_theme,
            "name": "Linear Dark Studio & Neon Emerald"
        },
        "VERCEL": {
            "bg": (255, 255, 255), # High-Contrast Pure White
            "heading_color": (0, 0, 0), # Pitch Black
            "sub_color": (80, 80, 80), # Dark Gray
            "render": render_vercel_theme,
            "name": "Vercel High-Contrast & Electric Cyan"
        },
        "ANTHROPIC": {
            "bg": (251, 247, 241), # Warm Editorial Cream
            "heading_color": (31, 29, 26), # Dark Espresso
            "sub_color": (95, 85, 75), # Muted Brown Slate
            "render": render_anthropic_theme,
            "name": "Anthropic Warm Editorial & Terracotta Ochre"
        }
    }

    config = template_config.get(template_choice, template_config["STRIPE"])

    bg = Image.new("RGBA", (W, H), config["bg"] + (255,))
    draw = ImageDraw.Draw(bg)

    font_heading = get_font_by_path("C:/Windows/Fonts/segoeuib.ttf", 48)
    font_subtext = get_font_by_path("C:/Windows/Fonts/segoeui.ttf", 21)

    usable_width = 860
    heading_lines = wrap_text_pixel_width(heading, font_heading, usable_width)[:2]
    subtext_lines = wrap_text_pixel_width(subtext, font_subtext, usable_width)[:2]

    line_h_head = 62
    line_h_sub = 32
    total_head_h = len(heading_lines) * line_h_head
    total_sub_h = len(subtext_lines) * line_h_sub
    divider_gap = 50

    total_content_h = total_head_h + divider_gap + 70 + total_sub_h
    start_y = (H - total_content_h) // 2

    heading_fill = config["heading_color"]
    sub_fill = config["sub_color"]

    # Render Heading
    curr_y = start_y
    for line in heading_lines:
        w = draw.textlength(line, font=font_heading)
        draw.text(((W - w) / 2, curr_y), line, font=font_heading, fill=heading_fill)
        curr_y += line_h_head

    # Render Visual Container
    element_height = config["render"](draw, W, H, curr_y + 15, element_detail)
    curr_y += element_height + 25

    # Render Subtext
    for line in subtext_lines:
        w = draw.textlength(line, font=font_subtext)
        draw.text(((W - w) / 2, curr_y), line, font=font_subtext, fill=sub_fill)
        curr_y += line_h_sub

    output_path = os.path.join(output_dir, f"draft_{draft_id}.png")
    bg.convert("RGB").save(output_path, "PNG")
    print(f"[Success] Hero Statement Graphic ({config['name']}) saved to {output_path}")
    return output_path
