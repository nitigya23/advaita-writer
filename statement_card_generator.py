"""
statement_card_generator.py
----------------------------
Generates a 1080x1080px bold minimalist statement quote-card graphic following strict layout,
content, color rotation, accent line variation, alignment rotation, and typography rules.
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

# Palette Registry for Rotation (No repeat in consecutive runs)
BACKGROUND_PALETTES = [
    {"name": "Deep Navy", "bg": (10, 20, 42), "gradient": (16, 38, 75)},
    {"name": "Forest Green", "bg": (12, 34, 24), "gradient": (20, 56, 40)},
    {"name": "Burgundy", "bg": (42, 10, 20), "gradient": (75, 16, 32)},
    {"name": "Charcoal", "bg": (18, 20, 26), "gradient": (32, 36, 48)},
    {"name": "Deep Purple", "bg": (26, 14, 42), "gradient": (48, 24, 75)},
    {"name": "Warm Terracotta", "bg": (48, 20, 14), "gradient": (80, 36, 24)}
]

ACCENT_COLORS = [
    {"name": "Gold", "rgb": (245, 185, 45)},
    {"name": "Coral", "rgb": (255, 110, 90)},
    {"name": "Mint", "rgb": (70, 225, 175)},
    {"name": "Sky Blue", "rgb": (80, 200, 245)}
]

DIVIDER_STYLES = ["wavy_squiggle", "zigzag", "dotted_arc", "single_swoosh", "geometric_bracket"]
ALIGNMENT_STYLES = ["centered", "left"]


def clean_text(text: str) -> str:
    if not text: return ""
    text = re.sub(r'https?://\S+', '', text)
    text = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text


def extract_headline_and_subtext_llm(title: str, summary: str, post_text: str) -> tuple[str, str]:
    """Extracts a short punchy headline (< 8 words) and 2-takeaway subtext using DeepSeek."""
    api_key = os.environ.get("DEEPSEEK_API_KEY")
    if not api_key:
        headline = " ".join(title.split()[:7]) if title else "AI Model Performance"
        subtext = summary[:110] if summary else "Key operational insights for tech teams."
        return headline, subtext

    url = "https://api.deepseek.com/chat/completions"
    headers = {"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"}

    system_prompt = (
        "You are an executive LinkedIn quote-card designer.\n"
        "Given the post details, output ONLY a JSON object with keys 'headline' and 'subtext':\n"
        "1. 'headline': A bold, punchy claim or hook (STRICTLY UNDER 8 WORDS, max 2 lines visual).\n"
        "2. 'subtext': The 'gist' containing EXACTLY the 2 key takeaways from the post condensed into 1-2 short sentences.\n"
    )
    user_prompt = f"Title: {title}\nSummary: {summary}\nPost Text: {post_text[:300]}"

    try:
        r = requests.post(url, headers=headers, json={
            "model": "deepseek-chat",
            "messages": [{"role": "system", "content": system_prompt}, {"role": "user", "content": user_prompt}],
            "temperature": 0.5,
            "response_format": {"type": "json_object"}
        }, timeout=10)
        data = r.json()["choices"][0]["message"]["content"]
        res = json.loads(data)
        headline = clean_text(res.get("headline", title))
        subtext = clean_text(res.get("subtext", summary))
        
        # Enforce max 8 words on headline
        words = headline.split()
        if len(words) > 8:
            headline = " ".join(words[:8])
            
        return headline, subtext
    except Exception as e:
        print(f"[LLM Card Extractor Warning] Defaulting fallback: {e}")
        words = clean_text(title).split()
        headline = " ".join(words[:7]) if words else "AI Strategy Shift"
        subtext = clean_text(summary)[:110]
        return headline, subtext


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


def get_fonts(font_style: str, headline_size: int, subtext_size: int):
    if font_style == "rounded":
        bold_paths = ["C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/arialbd.ttf"]
        reg_paths = ["C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/arial.ttf"]
    else:
        bold_paths = ["C:/Windows/Fonts/calibrib.ttf", "C:/Windows/Fonts/arialbd.ttf"]
        reg_paths = ["C:/Windows/Fonts/calibri.ttf", "C:/Windows/Fonts/arial.ttf"]

    bold_font = ImageFont.load_default()
    for p in bold_paths:
        if os.path.exists(p):
            bold_font = ImageFont.truetype(p, headline_size)
            break

    reg_font = ImageFont.load_default()
    for p in reg_paths:
        if os.path.exists(p):
            reg_font = ImageFont.truetype(p, subtext_size)
            break

    return bold_font, reg_font


def draw_divider_line(draw, style: str, cx: int, y: int, width: int, color_rgb: tuple, alignment: str):
    if alignment == "left":
        start_x = 110
        end_x = 110 + width
        cx = (start_x + end_x) // 2
    else:
        start_x = cx - width // 2
        end_x = cx + width // 2

    if style == "wavy_squiggle":
        points = []
        amplitude = 12
        for x_off in range(-width // 2, width // 2 + 1, 2):
            norm_x = (x_off / (width / 2)) * math.pi * 1.5
            y_off = math.sin(norm_x) * amplitude
            points.append((cx + x_off if alignment == "centered" else start_x + (x_off + width // 2), y + y_off))
        draw.line(points, fill=color_rgb + (255,), width=6)

    elif style == "zigzag":
        points = []
        zig_h = 10
        step = 20
        curr_x = start_x
        toggle = -1
        while curr_x <= end_x:
            points.append((curr_x, y + toggle * zig_h))
            curr_x += step
            toggle *= -1
        draw.line(points, fill=color_rgb + (255,), width=6)

    elif style == "dotted_arc":
        dot_radius = 4
        dot_spacing = 18
        num_dots = width // dot_spacing
        for i in range(num_dots):
            dx = start_x + i * dot_spacing
            dy = y - math.sin((i / max(1, num_dots - 1)) * math.pi) * 16
            draw.ellipse([dx - dot_radius, dy - dot_radius, dx + dot_radius, dy + dot_radius], fill=color_rgb + (255,))

    elif style == "single_swoosh":
        points = []
        for x_off in range(-width // 2, width // 2 + 1, 2):
            norm_x = (x_off / (width / 2))
            y_off = (norm_x ** 2) * 18 - 8
            points.append((cx + x_off if alignment == "centered" else start_x + (x_off + width // 2), y + y_off))
        draw.line(points, fill=color_rgb + (255,), width=6)

    elif style == "geometric_bracket":
        bracket_h = 14
        points = [
            (start_x, y - bracket_h),
            (start_x, y),
            (end_x, y),
            (end_x, y - bracket_h)
        ]
        draw.line(points, fill=color_rgb + (255,), width=5)


def generate_statement_quote_card(
    draft_id: int,
    title: str,
    summary: str,
    post_text: str = "",
    output_dir: str = "generated_images"
) -> str:
    """
    Generates a 1080x1080 statement quote-card graphic following strict rotation and layout rules.
    """
    os.makedirs(output_dir, exist_ok=True)
    W, H = 1080, 1080

    # 1. Deterministic Rotation Selection based on draft_id
    palette_idx = draft_id % len(BACKGROUND_PALETTES)
    bg_info = BACKGROUND_PALETTES[palette_idx]

    accent_idx = (draft_id + 1) % len(ACCENT_COLORS)
    accent_info = ACCENT_COLORS[accent_idx]

    divider_style = DIVIDER_STYLES[(draft_id + 2) % len(DIVIDER_STYLES)]
    alignment = ALIGNMENT_STYLES[(draft_id + 3) % len(ALIGNMENT_STYLES)]
    font_style = "rounded" if (draft_id % 2 == 0) else "sharp"
    use_spotlight = (draft_id % 3 == 0)

    # 2. Base Background Creation
    bg = Image.new("RGBA", (W, H), bg_info["bg"] + (255,))
    
    if use_spotlight:
        glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        glow_draw = ImageDraw.Draw(glow)
        center_x = W // 2 if alignment == "centered" else 300
        glow_draw.ellipse([center_x - 500, H // 2 - 500, center_x + 500, H // 2 + 500], fill=bg_info["gradient"] + (200,))
        glow = glow.filter(ImageFilter.GaussianBlur(160))
        img = Image.alpha_composite(bg, glow)
    else:
        img = bg

    draw = ImageDraw.Draw(img)

    # 3. Extract Content via LLM
    headline, subtext = extract_headline_and_subtext_llm(title, summary, post_text)

    # 4. Typography & Layout Setup
    font_headline, font_subtext = get_fonts(font_style, headline_size=90, subtext_size=38)

    padding_x = 110
    usable_width = W - (padding_x * 2)

    headline_lines = wrap_text_pixel_width(headline, font_headline, usable_width)[:2]  # Max 2 lines
    subtext_lines = wrap_text_pixel_width(subtext, font_subtext, usable_width)[:3]

    line_h_head = 110
    line_h_sub = 54
    total_head_h = len(headline_lines) * line_h_head
    total_sub_h = len(subtext_lines) * line_h_sub
    divider_gap = 75

    total_content_h = total_head_h + divider_gap + 40 + total_sub_h
    start_y = (H - total_content_h) // 2

    # 5. Render Headline (Large Bold Sans-Serif, Centered or Left)
    curr_y = start_y
    for line in headline_lines:
        if alignment == "centered":
            w = draw.textlength(line, font=font_headline)
            draw.text(((W - w) / 2, curr_y), line, font=font_headline, fill=(255, 255, 255))
        else:
            draw.text((padding_x, curr_y), line, font=font_headline, fill=(255, 255, 255))
        curr_y += line_h_head

    # 6. Render Accent Line / Divider
    divider_y = curr_y + 15
    draw_divider_line(draw, divider_style, W // 2, divider_y, 260, accent_info["rgb"], alignment)

    # 7. Render Subtext (Muted White/Gray)
    curr_y = divider_y + 65
    subtext_color = (215, 225, 240)
    for line in subtext_lines:
        if alignment == "centered":
            w = draw.textlength(line, font=font_subtext)
            draw.text(((W - w) / 2, curr_y), line, font=font_subtext, fill=subtext_color)
        else:
            draw.text((padding_x, curr_y), line, font=font_subtext, fill=subtext_color)
        curr_y += line_h_sub

    # 8. Save Final PNG
    out_path = os.path.join(output_dir, f"draft_{draft_id}.png")
    img.convert("RGB").save(out_path, quality=98)
    print(f"[Success] Statement Quote-Card saved to {out_path} ({bg_info['name']} | {accent_info['name']} | {divider_style} | {alignment})")
    return out_path
