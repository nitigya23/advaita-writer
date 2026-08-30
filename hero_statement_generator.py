"""
hero_statement_generator.py
---------------------------
Generates 1080x1080px LinkedIn Hero-Statement Graphics across 6 specialized developer-focused templates:
- TEMPLATE A: Navy terminal prompt
- TEMPLATE B: Forest green terminal window
- TEMPLATE C: Slate blue git graph
- TEMPLATE D: Espresso progress bar
- TEMPLATE E: Burgundy diff view
- TEMPLATE F: Deep teal growth curve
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
    """
    Extracts:
    1. heading: < 8 words sentence-case sharpest hook/claim
    2. subtext: 1-2 lines (2 key takeaways)
    3. template_choice: A, B, C, D, E, or F
    4. element_detail: relevant command/code/diff/label for the template
    """
    api_key = os.environ.get("DEEPSEEK_API_KEY")
    if not api_key:
        words = clean_text(title).split()
        heading = " ".join(words[:7]) if words else "Model Routing Cuts LLM Costs"
        subtext = clean_text(summary)[:110]
        return heading, subtext, "B", "git checkout -b feature/model-router"

    url = "https://api.deepseek.com/chat/completions"
    headers = {"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"}

    system_prompt = (
        "You are an expert LinkedIn Hero Graphic Art Director.\n"
        "Generate a LinkedIn hero-statement graphic (1080x1080px, square).\n"
        "Choose ONE of the six templates below per post, matching the template to the post's content:\n"
        "- TEMPLATE A (Navy terminal prompt, #0B1A33): Use when post is about mindset, discipline, or call to action. Divider: '$ <command>' in gold #F5C242 with cursor block.\n"
        "- TEMPLATE B (Forest green terminal window, #0F2A1E): Use when post is about debugging, tools, or technical lesson. Divider: terminal window with mint code #5FD897.\n"
        "- TEMPLATE C (Slate blue git graph, #151E30): Use when post is about growth, career journey, or collaboration. Divider: git branch diagram with green commit dots #5FD897.\n"
        "- TEMPLATE D (Espresso progress bar, #241812): Use when post is about stats, project status, or 'the hard part is X'. Divider: loading bar in orange #FF9457 with percentage label.\n"
        "- TEMPLATE E (Burgundy diff view, #331420): Use when post is about before/after, simplifying, or removing something. Divider: git diff lines prefixed '-' and '+'.\n"
        "- TEMPLATE F (Deep teal growth curve, #0A2A28): Use when post is about compounding effort, learning curves, or long-term skill. Divider: smooth upward curve in mint #5DCAA5.\n\n"
        "RULES:\n"
        "1. 'heading': Bold white sans-serif hook/claim from post, STRICTLY UNDER 8 WORDS, 2 lines max, sentence case only, no ALL CAPS.\n"
        "2. 'subtext': Muted lighter tone, 1-2 lines, 2 key takeaways pulled directly from actual content (never generic filler, sentence case).\n"
        "3. 'template_choice': Pick ONE of ['A', 'B', 'C', 'D', 'E', 'F'] based on 'when to use' rules.\n"
        "4. 'element_detail': A topically real and relevant code/command/diff/log string for this specific post.\n"
        "Output ONLY a JSON object with keys 'heading', 'subtext', 'template_choice', and 'element_detail'."
    )
    user_prompt = f"Title: {title}\nSummary: {summary}\nPost Text: {post_text[:300]}"

    try:
        r = requests.post(url, headers=headers, json={
            "model": "deepseek-chat",
            "messages": [{"role": "system", "content": system_prompt}, {"role": "user", "content": user_prompt}],
            "temperature": 0.4,
            "response_format": {"type": "json_object"}
        }, timeout=10)
        res = json.loads(r.json()["choices"][0]["message"]["content"])
        
        heading = clean_text(res.get("heading", title))
        words = heading.split()
        if len(words) > 8:
            heading = " ".join(words[:8])
            
        subtext = clean_text(res.get("subtext", summary))
        template_choice = res.get("template_choice", "B").upper()
        if template_choice not in ["A", "B", "C", "D", "E", "F"]:
            template_choice = "B"
            
        element_detail = res.get("element_detail", "$ python deploy_router.py")
        return heading, subtext, template_choice, element_detail

    except Exception as e:
        print(f"[Hero Extractor Warning]: {e}")
        words = clean_text(title).split()
        heading = " ".join(words[:7]) if words else "Model Routing Optimization"
        subtext = clean_text(summary)[:110]
        return heading, subtext, "A", "$ agy run --optimize"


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


def get_font_by_path(path: str, size: int):
    if os.path.exists(path):
        try:
            return ImageFont.truetype(path, size)
        except Exception:
            pass
    # Linux & Windows Font Fallback Paths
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


def render_template_A(draw, W, H, y, detail_text: str):
    """TEMPLATE A: Navy terminal prompt ($ <command> █)"""
    font_mono = get_font_by_path("C:/Windows/Fonts/consola.ttf", 24)
    clean_detail = detail_text.replace('\n', ' ').strip()
    cmd = clean_detail if clean_detail.startswith("$") else f"$ {clean_detail}"
    full_str = f"{cmd[:45]} "
    
    w_str = draw.textlength(full_str, font=font_mono)
    start_x = (W - w_str - 14) // 2
    
    # Command text in Gold #F5C242
    draw.text((start_x, y), full_str, font=font_mono, fill=(245, 194, 66))
    
    # Solid cursor block
    cursor_x = start_x + w_str + 2
    draw.rectangle([cursor_x, y + 4, cursor_x + 12, y + 26], fill=(245, 194, 66))
    return 45


def render_template_B(draw, W, H, y, detail_text: str):
    """TEMPLATE B: Forest green terminal window"""
    font_mono = get_font_by_path("C:/Windows/Fonts/consola.ttf", 22)
    
    box_w = 640
    box_h = 90
    box_x = (W - box_w) // 2
    box_y = y
    
    # Fill #153A29, stroke mint #5FD897
    draw.rounded_rectangle([box_x, box_y, box_x + box_w, box_y + box_h], radius=12, fill=(21, 58, 41), outline=(95, 216, 151), width=2)
    
    # 3 traffic dots
    draw.ellipse([box_x + 18, box_y + 16, box_x + 28, box_y + 26], fill=(255, 95, 86))
    draw.ellipse([box_x + 36, box_y + 16, box_x + 46, box_y + 26], fill=(255, 189, 46))
    draw.ellipse([box_x + 54, box_y + 16, box_x + 64, box_y + 26], fill=(39, 201, 63))
    
    # Code text inside in mint #5FD897
    clean_code = detail_text if detail_text else "model.optimize_latency(target_ms=400)"
    draw.text((box_x + 25, box_y + 45), clean_code[:45], font=font_mono, fill=(95, 216, 151))
    return box_h + 15


def render_template_C(draw, W, H, y, detail_text: str):
    """TEMPLATE C: Slate blue git graph"""
    cx = W // 2
    cy = y + 25
    
    # 2 branching paths in blue #6FB1E8 converging into green commit dots #5FD897
    # Main line
    draw.line([(cx - 180, cy), (cx + 180, cy)], fill=(111, 177, 232), width=4)
    # Branch curve
    draw.arc([cx - 90, cy - 30, cx + 90, cy + 30], 180, 360, fill=(111, 177, 232), width=4)
    
    # Commit dots
    dots = [cx - 150, cx - 50, cx + 50, cx + 150]
    for dx in dots:
        draw.ellipse([dx - 8, cy - 8, dx + 8, cy + 8], fill=(95, 216, 151), outline=(21, 30, 48), width=2)
        
    return 60


def render_template_D(draw, W, H, y, detail_text: str):
    """TEMPLATE D: Espresso progress bar"""
    font_bold = get_font_by_path("C:/Windows/Fonts/segoeuib.ttf", 22)
    
    bar_w = 580
    bar_h = 24
    bx = (W - bar_w) // 2
    by = y + 10
    
    # Track #3A281E
    draw.rounded_rectangle([bx, by, bx + bar_w, by + bar_h], radius=12, fill=(58, 40, 30))
    
    # Fill 76% #FF9457
    fill_w = int(bar_w * 0.76)
    draw.rounded_rectangle([bx, by, bx + fill_w, by + bar_h], radius=12, fill=(255, 148, 87))
    
    # Percentage label in orange
    label_text = detail_text if "%" in detail_text else "76% automated"
    w_lbl = draw.textlength(label_text, font=font_bold)
    draw.text(((W - w_lbl) / 2, by + bar_h + 10), label_text, font=font_bold, fill=(255, 148, 87))
    return bar_h + 45


def render_template_E(draw, W, H, y, detail_text: str):
    """TEMPLATE E: Modern Professional IDE Diff View Window"""
    font_mono = get_font_by_path("C:/Windows/Fonts/consola.ttf", 21)
    
    box_w = 660
    header_h = 34
    content_h = 80
    box_h = header_h + content_h
    bx = (W - box_w) // 2
    
    # Outer IDE Window Container with subtle outline stroke
    draw.rounded_rectangle([bx, y, bx + box_w, y + box_h], radius=12, fill=(18, 22, 32), outline=(50, 60, 85), width=2)
    
    # Header bar (#141824)
    draw.rounded_rectangle([bx, y, bx + box_w, y + header_h + 4], radius=12, fill=(20, 24, 36))
    draw.rectangle([bx, y + header_h - 4, bx + box_w, y + header_h + 4], fill=(20, 24, 36))
    
    # Window traffic light controls (🔴 🟡 🟢)
    draw.ellipse([bx + 16, y + 11, bx + 26, y + 21], fill=(255, 95, 86))
    draw.ellipse([bx + 34, y + 11, bx + 44, y + 21], fill=(255, 189, 46))
    draw.ellipse([bx + 52, y + 11, bx + 62, y + 21], fill=(39, 201, 63))
    
    line1 = "- custom_api_wrappers()"
    line2 = "+ mcp_protocol_engine()"
    if detail_text and "/" in detail_text:
        parts = detail_text.split("/")
        line1 = parts[0].strip()
        line2 = parts[1].strip()

    row_y1 = y + header_h + 6
    row_y2 = row_y1 + 36

    # Line 1: Red-tinted row (#3E1A1A bg, #F09595 text)
    draw.rectangle([bx + 2, row_y1, bx + box_w - 2, row_y1 + 32], fill=(62, 26, 26))
    draw.text((bx + 20, row_y1 + 5), line1[:42], font=font_mono, fill=(240, 149, 149))
    
    # Line 2: Green-tinted row (#173404 bg, #97C459 text)
    draw.rectangle([bx + 2, row_y2, bx + box_w - 2, row_y2 + 32], fill=(23, 52, 4))
    draw.text((bx + 20, row_y2 + 5), line2[:42], font=font_mono, fill=(151, 196, 89))
    
    return box_h + 20


def render_template_F(draw, W, H, y, detail_text: str):
    """TEMPLATE F: Deep teal growth curve"""
    cx = W // 2
    cy = y + 20
    
    # Smooth upward curve in mint #5DCAA5
    points_solid = []
    for x_off in range(-200, 100, 4):
        y_off = -math.pow((x_off + 200) / 300, 2) * 45
        points_solid.append((cx + x_off, cy + y_off + 25))
        
    draw.line(points_solid, fill=(93, 202, 165), width=5)
    
    # Dashed segment
    points_dashed = []
    for x_off in range(100, 200, 8):
        y_off = -math.pow((x_off + 200) / 300, 2) * 45
        draw.ellipse([cx + x_off - 2, cy + y_off + 23, cx + x_off + 2, cy + y_off + 27], fill=(93, 202, 165))
        
    # 4 Dot markers along solid path
    for p_x in [-180, -80, 20, 100]:
        p_y = -math.pow((p_x + 200) / 300, 2) * 45 + 25
        draw.ellipse([cx + p_x - 6, cy + p_y - 6, cx + p_x + 6, cy + p_y + 6], fill=(93, 202, 165), outline=(10, 42, 40), width=2)
        
def render_template_W(draw, W, H, y, detail_text: str):
    """TEMPLATE W: Clean Light Minimalist Executive Container Window"""
    font_mono = get_font_by_path("C:/Windows/Fonts/consola.ttf", 21)
    
    box_w = 660
    header_h = 36
    content_h = 80
    box_h = header_h + content_h
    bx = (W - box_w) // 2
    
    # Outer Card Container (#FFFFFF fill, #E2E8F0 stroke)
    draw.rounded_rectangle([bx, y, bx + box_w, y + box_h], radius=14, fill=(255, 255, 255), outline=(226, 232, 240), width=2)
    
    # Header bar (#F8FAFC)
    draw.rounded_rectangle([bx, y, bx + box_w, y + header_h + 4], radius=14, fill=(248, 250, 252))
    draw.rectangle([bx, y + header_h - 4, bx + box_w, y + header_h + 4], fill=(248, 250, 252))
    draw.line([bx, y + header_h, bx + box_w, y + header_h], fill=(226, 232, 240), width=1)
    
    # Window traffic light controls (🔴 🟡 🟢)
    draw.ellipse([bx + 16, y + 12, bx + 26, y + 22], fill=(239, 68, 68))
    draw.ellipse([bx + 34, y + 12, bx + 44, y + 22], fill=(245, 158, 11))
    draw.ellipse([bx + 52, y + 12, bx + 62, y + 22], fill=(16, 185, 129))
    
    line1 = "- custom_api_wrappers()"
    line2 = "+ mcp_protocol_engine()"
    if detail_text and "/" in detail_text:
        parts = detail_text.split("/")
        line1 = parts[0].strip()
        line2 = parts[1].strip()

    row_y1 = y + header_h + 6
    row_y2 = row_y1 + 36

    # Line 1: Soft red-tinted row (#FEF2F2 bg, #DC2626 text)
    draw.rectangle([bx + 2, row_y1, bx + box_w - 2, row_y1 + 32], fill=(254, 242, 242))
    draw.text((bx + 20, row_y1 + 5), line1[:42], font=font_mono, fill=(220, 38, 38))
    
    # Line 2: Soft green-tinted row (#F0FDF4 bg, #16A34A text)
    draw.rectangle([bx + 2, row_y2, bx + box_w - 2, row_y2 + 32], fill=(240, 253, 244))
    draw.text((bx + 20, row_y2 + 5), line2[:42], font=font_mono, fill=(22, 163, 74))
    
    return box_h + 20


def generate_hero_statement_graphic(
    draft_id: int,
    title: str,
    summary: str,
    post_text: str = "",
    output_dir: str = "generated_images",
    force_template: str = None
) -> str:
    os.makedirs(output_dir, exist_ok=True)
    W, H = 1080, 1080

    # 1. LLM Extract Heading, Subtext, Template Choice, and Detail
    heading, subtext, template_choice, element_detail = extract_hero_content(title, summary, post_text)

    if force_template:
        template_choice = force_template.upper()

    # Systematic rotation across 14 vibrant bright, high-contrast colors:
    # L (Lively Cyan Teal), M (Vibrant Magenta), SG (Sea Green), T (Burnt Terracotta), S (Royal Sapphire),
    # V (Velvet Purple), X (Dark Teal Oxide), G (Emerald Green), E (Burgundy), D (Espresso), C (Slate Blue), A (Navy), R (Crimson), I (Midnight Indigo)
    ROTATION_ORDER = ["L", "M", "SG", "T", "S", "V", "X", "G", "E", "D", "C", "A", "R", "I"]
    
    # Override template_choice using draft_id rotation to ensure distinct creative colors per post
    if not force_template:
        template_choice = ROTATION_ORDER[draft_id % len(ROTATION_ORDER)]

    # 2. Creative Template Config Map across 12 modern tech colors
    template_config = {
        "A": {"bg": (11, 26, 51), "sub_color": (201, 211, 224), "render": render_template_A, "name": "Navy terminal prompt"},
        "I": {"bg": (18, 24, 56), "sub_color": (197, 213, 245), "render": render_template_A, "name": "Midnight Indigo terminal prompt"},
        "T": {"bg": (78, 34, 24), "sub_color": (242, 210, 196), "render": render_template_D, "name": "Burnt Terracotta progress bar"},
        "S": {"bg": (15, 36, 72), "sub_color": (194, 216, 247), "render": render_template_C, "name": "Royal Sapphire git graph"},
        "V": {"bg": (34, 18, 59), "sub_color": (226, 208, 248), "render": render_template_E, "name": "Velvet Purple diff view"},
        "X": {"bg": (15, 50, 53), "sub_color": (196, 236, 235), "render": render_template_F, "name": "Dark Teal Oxide growth curve"},
        "G": {"bg": (10, 52, 38), "sub_color": (186, 234, 222), "render": render_template_B, "name": "Emerald Green terminal window"},
        "L": {"bg": (14, 80, 96), "sub_color": (200, 240, 255), "render": render_template_D, "name": "Lively Bright Cyan Teal progress bar"},
        "M": {"bg": (90, 18, 72), "sub_color": (240, 208, 248), "render": render_template_E, "name": "Vibrant Magenta diff view"},
        "SG": {"bg": (12, 74, 66), "sub_color": (178, 236, 226), "render": render_template_F, "name": "Sea Green growth curve"},
        "B": {"bg": (15, 42, 30), "sub_color": (185, 217, 200), "render": render_template_B, "name": "Forest green terminal window"},
        "C": {"bg": (21, 30, 48), "sub_color": (183, 195, 214), "render": render_template_C, "name": "Slate blue git graph"},
        "D": {"bg": (36, 24, 18), "sub_color": (217, 196, 180), "render": render_template_D, "name": "Espresso progress bar"},
        "E": {"bg": (51, 20, 32), "sub_color": (224, 191, 203), "render": render_template_E, "name": "Burgundy diff view"},
        "F": {"bg": (10, 42, 40), "sub_color": (169, 207, 198), "render": render_template_F, "name": "Deep teal growth curve"},
        "R": {"bg": (92, 20, 32), "sub_color": (242, 196, 206), "render": render_template_E, "name": "Reddish Crimson diff view"},
        "P": {"bg": (42, 16, 56), "sub_color": (220, 195, 235), "render": render_template_E, "name": "Deep Plum diff view"},
        "K": {"bg": (24, 28, 36), "sub_color": (195, 205, 225), "render": render_template_E, "name": "Royal Charcoal diff view"},
        "W": {"bg": (248, 250, 252), "heading_color": (15, 23, 42), "sub_color": (71, 85, 105), "render": render_template_W, "name": "Clean Light Minimalist Executive Container"}
    }

    config = template_config.get(template_choice, template_config["W"])

    # 3. Canvas Creation
    bg = Image.new("RGBA", (W, H), config["bg"] + (255,))
    draw = ImageDraw.Draw(bg)

    # 4. Fonts (~48px bold white heading, ~20px subtext)
    font_heading = get_font_by_path("C:/Windows/Fonts/segoeuib.ttf", 48)
    font_subtext = get_font_by_path("C:/Windows/Fonts/segoeui.ttf", 21)

    # 5. Text Wrapping & Metrics
    usable_width = 860
    heading_lines = wrap_text_pixel_width(heading, font_heading, usable_width)[:2] # 2 lines max
    subtext_lines = wrap_text_pixel_width(subtext, font_subtext, usable_width)[:2] # 1-2 lines max

    line_h_head = 62
    line_h_sub = 32
    total_head_h = len(heading_lines) * line_h_head
    total_sub_h = len(subtext_lines) * line_h_sub
    divider_gap = 50

    total_content_h = total_head_h + divider_gap + 70 + total_sub_h
    start_y = (H - total_content_h) // 2

    heading_fill = config.get("heading_color", (255, 255, 255))
    sub_fill = config.get("sub_color", (201, 211, 224))

    # 6. Render Bold Heading (Sentence Case, Max 2 lines)
    curr_y = start_y
    for line in heading_lines:
        w = draw.textlength(line, font=font_heading)
        draw.text(((W - w) / 2, curr_y), line, font=font_heading, fill=heading_fill)
        curr_y += line_h_head

    # 7. Render Template-Specific Technical Divider Element
    div_y = curr_y + 15
    rendered_div_h = config["render"](draw, W, H, div_y, element_detail)

    # 8. Render Subtext (Muted Accent Tone, Centered, 1-2 lines)
    curr_y = div_y + rendered_div_h + 30
    for line in subtext_lines:
        w = draw.textlength(line, font=font_subtext)
        draw.text(((W - w) / 2, curr_y), line, font=font_subtext, fill=sub_fill)
        curr_y += line_h_sub

    # 9. Save Final Output
    out_path = os.path.join(output_dir, f"draft_{draft_id}.png")
    bg.convert("RGB").save(out_path, quality=98)
    print(f"[Success] Hero Statement Graphic (Template {template_choice}: {config['name']}) saved to {out_path}")
    return out_path
