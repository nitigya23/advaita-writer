"""
hero_statement_generator.py
---------------------------
50-Color Dynamic Vibrant Tech Infographic Engine.
Generates 50 unique, high-contrast, rich vibrant color themes so every post over 50 consecutive runs gets a completely unique background color!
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


def extract_hero_content(title: str, summary: str, post_text: str) -> tuple[str, str, str]:
    api_key = os.environ.get("DEEPSEEK_API_KEY")
    if not api_key:
        words = clean_text(title).split()
        heading = " ".join(words[:7]) if words else "Why top AI teams abandon prompt engineering"
        subtext = clean_text(summary)[:110]
        return heading, subtext, "- custom_api_wrappers() / + mcp_protocol_engine()"

    url = "https://api.deepseek.com/chat/completions"
    headers = {"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"}
    
    prompt = f"""
    You are a principal visual designer creating vibrant high-contrast tech graphics.
    Convert this post into a high-impact statement.
    Title: {title}
    Summary: {summary}
    Post Text: {post_text[:600]}
    
    Return ONLY a JSON object:
    {{
       "heading": "<5-8 words sharpest hook sentence-case>",
       "subtext": "<12-18 words crisp takeaway>",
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
        return content.get('heading', title[:45]), content.get('subtext', summary[:100]), content.get('detail', "- custom_wrappers() / + state_machine_engine()")
    except Exception:
        return title[:50], summary[:100], "- custom_wrappers() / + state_machine_engine()"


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
# 🎨 50 VIBRANT COLOR PALETTES MATRIX
# ==============================================================================
COLOR_PALETTES = [
    # 1-10: VIOLET & PURPLE SPECTRUM
    {"name": "Deep Violet", "bg": (42, 14, 69), "card": (60, 22, 97), "stroke": (157, 78, 221), "accent1": (255, 0, 127), "accent2": (0, 240, 255)},
    {"name": "Luminous Plum", "bg": (74, 18, 72), "card": (95, 25, 90), "stroke": (210, 90, 200), "accent1": (255, 100, 200), "accent2": (100, 240, 255)},
    {"name": "Electric Grape", "bg": (61, 16, 84), "card": (80, 22, 110), "stroke": (180, 80, 240), "accent1": (255, 50, 180), "accent2": (50, 220, 255)},
    {"name": "Neon Indigo", "bg": (37, 14, 74), "card": (52, 20, 100), "stroke": (140, 70, 240), "accent1": (255, 0, 150), "accent2": (0, 220, 255)},
    {"name": "Royal Amethyst", "bg": (66, 18, 85), "card": (85, 25, 110), "stroke": (190, 90, 240), "accent1": (255, 80, 200), "accent2": (80, 230, 255)},
    {"name": "Dark Orchid", "bg": (54, 14, 69), "card": (72, 20, 90), "stroke": (170, 70, 210), "accent1": (255, 60, 170), "accent2": (60, 210, 255)},
    {"name": "Vibrant Lavender", "bg": (78, 20, 90), "card": (98, 28, 115), "stroke": (210, 100, 255), "accent1": (255, 120, 220), "accent2": (120, 240, 255)},
    {"name": "Electric Magenta", "bg": (90, 14, 75), "card": (115, 20, 95), "stroke": (240, 70, 210), "accent1": (255, 50, 180), "accent2": (50, 255, 220)},
    {"name": "Deep Wine Purple", "bg": (68, 10, 48), "card": (90, 16, 65), "stroke": (200, 60, 150), "accent1": (255, 80, 160), "accent2": (80, 220, 255)},
    {"name": "Plum Sapphire", "bg": (51, 12, 72), "card": (70, 18, 95), "stroke": (160, 60, 220), "accent1": (255, 70, 190), "accent2": (70, 210, 255)},

    # 11-20: TEAL, EMERALD & GREEN SPECTRUM
    {"name": "Sea Green Teal", "bg": (12, 74, 66), "card": (18, 95, 85), "stroke": (0, 230, 190), "accent1": (255, 120, 150), "accent2": (0, 255, 190)},
    {"name": "Luminous Emerald", "bg": (7, 53, 43), "card": (13, 75, 62), "stroke": (0, 255, 171), "accent1": (255, 100, 140), "accent2": (0, 255, 171)},
    {"name": "Cyan Teal", "bg": (14, 80, 96), "card": (20, 105, 125), "stroke": (0, 220, 255), "accent1": (255, 130, 100), "accent2": (0, 240, 255)},
    {"name": "Deep Forest", "bg": (10, 52, 38), "card": (16, 75, 55), "stroke": (40, 220, 150), "accent1": (255, 110, 130), "accent2": (40, 255, 170)},
    {"name": "Cyber Teal", "bg": (8, 74, 72), "card": (14, 98, 95), "stroke": (0, 240, 220), "accent1": (255, 100, 160), "accent2": (0, 255, 230)},
    {"name": "Dark Jade", "bg": (6, 61, 50), "card": (12, 85, 70), "stroke": (30, 230, 180), "accent1": (255, 120, 140), "accent2": (30, 255, 190)},
    {"name": "Electric Mint", "bg": (4, 68, 56), "card": (10, 92, 76), "stroke": (20, 255, 190), "accent1": (255, 90, 150), "accent2": (20, 255, 200)},
    {"name": "Oceanic Cyan", "bg": (10, 66, 80), "card": (16, 90, 108), "stroke": (0, 210, 255), "accent1": (255, 140, 110), "accent2": (0, 230, 255)},
    {"name": "Deep Aegean", "bg": (9, 60, 74), "card": (15, 82, 100), "stroke": (0, 200, 240), "accent1": (255, 120, 120), "accent2": (0, 220, 255)},
    {"name": "Luminous Pine", "bg": (6, 56, 42), "card": (12, 78, 58), "stroke": (10, 240, 160), "accent1": (255, 110, 130), "accent2": (10, 255, 170)},

    # 21-30: TERRACOTTA, SUNSET & ORANGE SPECTRUM
    {"name": "Burnt Terracotta", "bg": (74, 18, 8), "card": (97, 27, 13), "stroke": (255, 107, 74), "accent1": (255, 85, 0), "accent2": (255, 189, 46)},
    {"name": "Sunset Amber", "bg": (82, 24, 8), "card": (108, 34, 12), "stroke": (255, 125, 60), "accent1": (255, 100, 0), "accent2": (255, 200, 50)},
    {"name": "Dark Rust", "bg": (90, 30, 10), "card": (118, 40, 15), "stroke": (255, 140, 70), "accent1": (255, 110, 20), "accent2": (255, 210, 60)},
    {"name": "Solar Crimson", "bg": (92, 20, 32), "card": (120, 28, 44), "stroke": (255, 80, 110), "accent1": (255, 40, 90), "accent2": (255, 180, 80)},
    {"name": "Luminous Copper", "bg": (78, 27, 10), "card": (102, 36, 14), "stroke": (255, 130, 65), "accent1": (255, 95, 10), "accent2": (255, 195, 55)},
    {"name": "Deep Ochre", "bg": (76, 32, 9), "card": (100, 42, 13), "stroke": (255, 150, 60), "accent1": (255, 120, 0), "accent2": (255, 215, 65)},
    {"name": "Electric Coral", "bg": (88, 22, 16), "card": (115, 30, 22), "stroke": (255, 100, 85), "accent1": (255, 60, 60), "accent2": (255, 185, 75)},
    {"name": "Warm Sienna", "bg": (74, 22, 13), "card": (98, 30, 18), "stroke": (255, 115, 75), "accent1": (255, 75, 30), "accent2": (255, 190, 60)},
    {"name": "Mahogany Fire", "bg": (80, 16, 8), "card": (106, 24, 12), "stroke": (255, 90, 50), "accent1": (255, 50, 0), "accent2": (255, 175, 45)},
    {"name": "Dark Persimmon", "bg": (84, 20, 9), "card": (110, 28, 14), "stroke": (255, 105, 60), "accent1": (255, 70, 0), "accent2": (255, 185, 50)},

    # 31-40: COBALT, SAPPHIRE & BLUE SPECTRUM
    {"name": "Royal Cobalt", "bg": (11, 34, 70), "card": (19, 49, 92), "stroke": (255, 183, 3), "accent1": (255, 95, 86), "accent2": (142, 202, 230)},
    {"name": "Deep Sapphire", "bg": (15, 36, 72), "card": (24, 52, 98), "stroke": (80, 180, 255), "accent1": (255, 110, 150), "accent2": (80, 220, 255)},
    {"name": "Midnight Indigo", "bg": (18, 24, 56), "card": (28, 36, 80), "stroke": (120, 140, 255), "accent1": (255, 100, 180), "accent2": (120, 200, 255)},
    {"name": "Electric Slate Blue", "bg": (21, 30, 48), "card": (32, 44, 70), "stroke": (100, 160, 240), "accent1": (255, 120, 160), "accent2": (100, 210, 255)},
    {"name": "Oceanic Cobalt", "bg": (10, 42, 80), "card": (18, 58, 108), "stroke": (0, 190, 255), "accent1": (255, 130, 120), "accent2": (0, 230, 255)},
    {"name": "Luminous Ultramarine", "bg": (14, 31, 75), "card": (22, 44, 102), "stroke": (90, 150, 255), "accent1": (255, 105, 170), "accent2": (90, 210, 255)},
    {"name": "Deep Marine", "bg": (8, 32, 66), "card": (14, 46, 92), "stroke": (60, 170, 250), "accent1": (255, 115, 140), "accent2": (60, 220, 255)},
    {"name": "Cyber Blue", "bg": (9, 38, 78), "card": (15, 54, 106), "stroke": (0, 180, 255), "accent1": (255, 125, 130), "accent2": (0, 240, 255)},
    {"name": "Dark Cerulean", "bg": (13, 40, 69), "card": (21, 56, 95), "stroke": (70, 175, 245), "accent1": (255, 120, 145), "accent2": (70, 225, 255)},
    {"name": "Royal Navy Blue", "bg": (10, 28, 56), "card": (18, 40, 78), "stroke": (90, 160, 245), "accent1": (255, 105, 150), "accent2": (90, 210, 255)},

    # 41-50: CRIMSON, FUCHSIA & ROSE SPECTRUM
    {"name": "Deep Crimson", "bg": (92, 20, 32), "card": (120, 28, 44), "stroke": (255, 90, 120), "accent1": (255, 40, 80), "accent2": (255, 190, 120)},
    {"name": "Luminous Fuchsia", "bg": (84, 10, 56), "card": (110, 16, 74), "stroke": (255, 60, 180), "accent1": (255, 0, 130), "accent2": (100, 240, 255)},
    {"name": "Dark Mulberry", "bg": (78, 8, 46), "card": (102, 14, 62), "stroke": (240, 50, 160), "accent1": (255, 30, 120), "accent2": (80, 230, 255)},
    {"name": "Electric Rose", "bg": (88, 10, 48), "card": (115, 16, 64), "stroke": (255, 70, 160), "accent1": (255, 20, 110), "accent2": (90, 235, 255)},
    {"name": "Royal Burgundy", "bg": (80, 10, 36), "card": (105, 15, 48), "stroke": (245, 60, 130), "accent1": (255, 30, 90), "accent2": (255, 180, 100)},
    {"name": "Deep Wine Red", "bg": (72, 10, 32), "card": (95, 14, 42), "stroke": (235, 50, 115), "accent1": (255, 20, 80), "accent2": (255, 170, 90)},
    {"name": "Dark Maroon", "bg": (82, 8, 28), "card": (108, 12, 38), "stroke": (250, 55, 105), "accent1": (255, 15, 70), "accent2": (255, 175, 85)},
    {"name": "Luminous Ruby", "bg": (90, 8, 34), "card": (118, 12, 46), "stroke": (255, 65, 115), "accent1": (255, 25, 75), "accent2": (255, 185, 95)},
    {"name": "Velvet Crimson", "bg": (74, 10, 28), "card": (98, 14, 38), "stroke": (230, 45, 95), "accent1": (255, 10, 60), "accent2": (255, 165, 80)},
    {"name": "Rich Berry", "bg": (86, 12, 40), "card": (112, 18, 54), "stroke": (255, 75, 140), "accent1": (255, 25, 100), "accent2": (110, 230, 255)}
]


def render_vibrant_card(draw, W, H, y, detail_text: str, palette: dict):
    font_mono = get_font_by_path("C:/Windows/Fonts/consola.ttf", 21)
    box_w = 680
    header_h = 38
    content_h = 82
    box_h = header_h + content_h
    bx = (W - box_w) // 2

    # Outer Container Frame
    draw.rounded_rectangle([bx, y, bx + box_w, y + box_h], radius=14, fill=palette["card"], outline=palette["stroke"], width=2)
    
    # Title bar
    header_bg = (int(palette["card"][0] * 1.2), int(palette["card"][1] * 1.2), int(palette["card"][2] * 1.2))
    header_bg = (min(255, header_bg[0]), min(255, header_bg[1]), min(255, header_bg[2]))
    
    draw.rounded_rectangle([bx, y, bx + box_w, y + header_h + 4], radius=14, fill=header_bg)
    draw.rectangle([bx, y + header_h - 4, bx + box_w, y + header_h + 4], fill=header_bg)
    draw.line([bx, y + header_h, bx + box_w, y + header_h], fill=palette["stroke"], width=1)
    
    # Traffic light controls
    draw.ellipse([bx + 16, y + 13, bx + 26, y + 23], fill=palette["accent1"])
    draw.ellipse([bx + 34, y + 13, bx + 44, y + 23], fill=(255, 189, 46))
    draw.ellipse([bx + 52, y + 13, bx + 62, y + 23], fill=palette["accent2"])
    
    line1 = "- custom_api_wrappers()"
    line2 = "+ mcp_protocol_engine()"
    if detail_text and "/" in detail_text:
        parts = detail_text.split("/")
        line1 = parts[0].strip()
        line2 = parts[1].strip()

    row_y1 = y + header_h + 6
    row_y2 = row_y1 + 36

    # Deletion line row
    row_del_bg = (int(palette["card"][0] * 1.4), int(palette["card"][1] * 0.5), int(palette["card"][2] * 0.5))
    draw.rectangle([bx + 2, row_y1, bx + box_w - 2, row_y1 + 32], fill=(min(255, row_del_bg[0]), row_del_bg[1], row_del_bg[2]))
    draw.text((bx + 20, row_y1 + 5), line1[:44], font=font_mono, fill=(255, 140, 160))
    
    # Addition line row
    row_add_bg = (int(palette["card"][0] * 0.4), int(palette["card"][1] * 1.4), int(palette["card"][2] * 1.2))
    draw.rectangle([bx + 2, row_y2, bx + box_w - 2, row_y2 + 32], fill=(row_add_bg[0], min(255, row_add_bg[1]), min(255, row_add_bg[2])))
    draw.text((bx + 20, row_y2 + 5), line2[:44], font=font_mono, fill=palette["accent2"])
    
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

    heading, subtext, element_detail = extract_hero_content(title, summary, post_text)

    # 50 Dynamic Palettes Rotation
    palette_idx = draft_id % len(COLOR_PALETTES)
    if force_template:
        try:
            palette_idx = int(force_template) % len(COLOR_PALETTES)
        except Exception:
            palette_idx = draft_id % len(COLOR_PALETTES)

    palette = COLOR_PALETTES[palette_idx]

    bg = Image.new("RGBA", (W, H), palette["bg"] + (255,))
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

    # Render Heading
    curr_y = start_y
    for line in heading_lines:
        w = draw.textlength(line, font=font_heading)
        draw.text(((W - w) / 2, curr_y), line, font=font_heading, fill=(255, 255, 255))
        curr_y += line_h_head

    # Render Visual Card
    element_height = render_vibrant_card(draw, W, H, curr_y + 15, element_detail, palette)
    curr_y += element_height + 25

    # Render Subtext
    sub_fill = (220, 230, 245)
    for line in subtext_lines:
        w = draw.textlength(line, font=font_subtext)
        draw.text(((W - w) / 2, curr_y), line, font=font_subtext, fill=sub_fill)
        curr_y += line_h_sub

    output_path = os.path.join(output_dir, f"draft_{draft_id}.png")
    bg.convert("RGB").save(output_path, "PNG")
    print(f"[Success] Hero Statement Graphic (Palette #{palette_idx+1}: {palette['name']}) saved to {output_path}")
    return output_path
