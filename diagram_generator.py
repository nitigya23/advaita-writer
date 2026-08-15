"""
diagram_generator.py
--------------------
Generates a branded PNG infographic or full-bleed photo quote card from a LinkedIn post draft.
"""

import os
import io
import argparse
import re
import json
import requests
import urllib.parse
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter
from dotenv import load_dotenv

load_dotenv()

# Brand Colors
BG_COLOR = "#F7F7F4"       # Warm neutral
INK_COLOR = "#1C1F26"      # Dark ink for main text
TEAL_COLOR = "#1B6B5C"     # Advaita Teal
TEAL_LIGHT = "#EAF2F1"     # Very light tint of teal (~90% white mix)
INDIGO_COLOR = "#4A5FBF"   # CTA Indigo

def parse_post(text: str) -> dict:
    """Parses a post sequentially by paragraphs, since labels are removed."""
    # Aggressively strip legacy labels from old posts just in case
    for legacy_label in ["Hook:", "Insight:", "Why it matters:", "Advaita perspective:", "CTA:"]:
        text = text.replace(legacy_label, "")
        
    # Split by double newlines or similar to get paragraphs
    paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]
    parsed = {}
    
    if len(paragraphs) > 0: parsed["Hook"] = paragraphs[0]
    if len(paragraphs) > 1: parsed["Insight"] = paragraphs[1]
    if len(paragraphs) > 2: parsed["Why it matters"] = paragraphs[2]
    if len(paragraphs) > 3: parsed["Advaita perspective"] = paragraphs[3]
    if len(paragraphs) > 4: parsed["CTA"] = paragraphs[4]
    
    return parsed


def get_fonts() -> tuple[dict, dict]:
    """Loads fonts, falling back to Segoe UI if Inter is missing."""
    font_paths = {
        "regular": ["fonts/Inter-Regular.ttf", "C:/Windows/Fonts/segoeui.ttf"],
        "bold": ["fonts/Inter-Bold.ttf", "C:/Windows/Fonts/segoeuib.ttf"]
    }
    
    sizes = {"title": 64, "subtitle": 36, "label": 28, "body": 36, "cta": 42}
    loaded_fonts = {}
    used_paths = {}
    
    try:
        reg_path = next((p for p in font_paths["regular"] if os.path.exists(p)), None)
        bold_path = next((p for p in font_paths["bold"] if os.path.exists(p)), None)
        
        if not reg_path or not bold_path:
            raise FileNotFoundError("Could not find required .ttf files (Inter or Segoe UI).")
            
        loaded_fonts = {
            "title": ImageFont.truetype(bold_path, sizes["title"]),
            "subtitle": ImageFont.truetype(reg_path, sizes["subtitle"]),
            "label": ImageFont.truetype(bold_path, sizes["label"]),
            "body": ImageFont.truetype(reg_path, sizes["body"]),
            "cta": ImageFont.truetype(bold_path, sizes["cta"]),
        }
        used_paths = {"regular": reg_path, "bold": bold_path}
        
    except Exception as e:
        print(f"Warning - Font loading error: {e}")
        print("Falling back to Pillow's default bitmap font (layout will be misaligned).")
        default_font = ImageFont.load_default()
        loaded_fonts = {k: default_font for k in sizes.keys()}
        used_paths = {"regular": "default", "bold": "default"}
        
    return loaded_fonts, used_paths

def draw_rounded_rect(draw, xy, radius, fill):
    """Draws a solid rounded rectangle. xy is [x0, y0, x1, y1]."""
    x0, y0, x1, y1 = xy
    draw.rectangle([x0, y0 + radius, x1, y1 - radius], fill=fill)
    draw.rectangle([x0 + radius, y0, x1 - radius, y1], fill=fill)
    draw.pieslice([x0, y0, x0 + radius * 2, y0 + radius * 2], 180, 270, fill=fill)
    draw.pieslice([x1 - radius * 2, y0, x1, y0 + radius * 2], 270, 360, fill=fill)
    draw.pieslice([x0, y1 - radius * 2, x0 + radius * 2, y1], 90, 180, fill=fill)
    draw.pieslice([x1 - radius * 2, y1 - radius * 2, x1, y1], 0, 90, fill=fill)

def wrap_text(draw, text, font, max_width):
    """Wraps text into a list of lines fitting within max_width."""
    words = text.split()
    lines = []
    current_line = []
    
    for word in words:
        current_line.append(word)
        line_str = " ".join(current_line)
        bbox = draw.textbbox((0, 0), line_str, font=font)
        if bbox[2] - bbox[0] > max_width:
            if len(current_line) == 1:
                lines.append(current_line[0])
                current_line = []
            else:
                current_line.pop()
                lines.append(" ".join(current_line))
                current_line = [word]
                
    if current_line:
        lines.append(" ".join(current_line))
    return lines


# ==============================================================================
# LOCAL GENERATOR HELPER FUNCTIONS
# ==============================================================================

def extract_stat(post_text: str) -> tuple[str | None, str]:
    """Scans for standout numbers/stats and grabs a short preceding label."""
    pattern = r'(\$\d+(?:,\d{3})*(?:\.\d+)?(?:[KMBkmb])?|\d+(?:\.\d+)?%|\d+(?:,\d{3})*(?:\.\d+)?\s*(?:million|billion|thousand|hours|days|x|X))'
    matches = re.findall(pattern, post_text)
    if not matches:
        return None, ""
        
    stat = matches[0]
    
    # Simple context extraction: get the 3 words immediately preceding the stat
    parts = post_text.split(stat, 1)
    if parts[0].strip():
        preceding_words = parts[0].strip().split()[-3:]
        label = " ".join(preceding_words).strip(" :.,-")
        return stat, label
        
    return stat, ""

def get_pillar_icon(content_pillar: str) -> str:
    """Returns the file path to the correct icon based on content_pillar."""
    mapping = {
        "AI News": "icons/brain.png",
        "Business Use Case": "icons/briefcase.png",
        "Case Study": "icons/bar-chart.png",
        "Founder Insight": "icons/lightbulb.png"
    }
    return mapping.get(content_pillar, "icons/lightbulb.png")

import random

def generate_brand_background(size: tuple, seed_string: str = "") -> Image.Image:
    """Generates an abstract background with soft overlapping rounded shapes, dynamically seeded."""
    if seed_string:
        random.seed(seed_string)
        
    W, H = size
    bg = Image.new("RGBA", (W, H), BG_COLOR)
    
    # Create an overlay for the translucent shapes
    overlay = Image.new("RGBA", (W, H), (255, 255, 255, 0))
    draw = ImageDraw.Draw(overlay)
    
    base_colors = [
        (27, 107, 92),   # Teal
        (74, 95, 191),   # Indigo
        (200, 120, 50),  # Soft Orange
        (160, 60, 100),  # Soft Berry
        (40, 140, 130),  # Mint
        (100, 60, 180)   # Violet
    ]
    
    num_blobs = random.randint(2, 4) if seed_string else 2
    for _ in range(num_blobs):
        x1 = random.randint(-400, W - 200)
        y1 = random.randint(-400, H - 200)
        bw = random.randint(800, 1200)
        bh = random.randint(800, 1200)
        color = random.choice(base_colors)
        alpha = random.randint(20, 45)
        draw.ellipse([x1, y1, x1 + bw, y1 + bh], fill=color + (alpha,))
        
    # Reset seed so we don't affect other operations
    random.seed()
    
    return Image.alpha_composite(bg, overlay).convert("RGB")


# ==============================================================================
# MAIN GENERATOR PIPELINES
# ==============================================================================

def generate_local_card(draft_id: int, post_text: str, topic_title: str,
                        content_pillar: str = "", output_dir: str = "generated_images") -> str:
    """
    New primary generator: fully local branded visual card using stats or icons.
    """
    parsed = parse_post(post_text)
    fonts, used_paths = get_fonts()
    
    W, H = 1200, 1200
    margin = 100
    usable_width = W - (margin * 2)
    
    # 1. Background
    img = generate_brand_background((W, H), topic_title)
    draw = ImageDraw.Draw(img)
    
    current_y = margin
    
    # 2 & 3. Stat OR Icon (Upper portion)
    stat, label = extract_stat(post_text)
    
    if stat:
        # Dynamic font sizing for stat to prevent overflow
        stat_size = 140
        while stat_size >= 60:
            try:
                stat_font = ImageFont.truetype(used_paths["bold"], stat_size)
            except:
                stat_font = fonts["title"]
                break
                
            bbox = draw.textbbox((0, 0), stat, font=stat_font)
            if bbox[2] - bbox[0] <= usable_width:
                break
            stat_size -= 10
            
        # Draw Stat (with fallback wrapping if 60px still overflows)
        stat_lines = wrap_text(draw, stat, stat_font, usable_width)
        for line in stat_lines:
            draw.text((margin, current_y), line, font=stat_font, fill=TEAL_COLOR)
            bbox = draw.textbbox((0, 0), line, font=stat_font)
            current_y += (bbox[3] - bbox[1]) + 20
        
        # Label handling
        if label:
            label_size = 40
            while label_size >= 24:
                try:
                    label_font = ImageFont.truetype(used_paths["regular"], label_size)
                except:
                    label_font = fonts["subtitle"]
                    break
                    
                bbox = draw.textbbox((0, 0), label.upper(), font=label_font)
                if bbox[2] - bbox[0] <= usable_width:
                    break
                label_size -= 4
                
            label_lines = wrap_text(draw, label.upper(), label_font, usable_width)
            for line in label_lines:
                draw.text((margin, current_y), line, font=label_font, fill=INDIGO_COLOR)
                bbox = draw.textbbox((0, 0), line, font=label_font)
                current_y += (bbox[3] - bbox[1]) + 10
                
            current_y += 50
        else:
            current_y += 40
    else:
        # Paste Icon (fallback if no stat found)
        icon_path = get_pillar_icon(content_pillar)
        if os.path.exists(icon_path):
            icon = Image.open(icon_path).convert("RGBA")
            # Resize icon if necessary
            icon = icon.resize((120, 120), Image.Resampling.LANCZOS)
            img.paste(icon, (margin, current_y), mask=icon)
            current_y += 120 + 40
        else:
            current_y += 40
            
    # 4. Text layout (Hook, boxes, CTA)
    
    # Hook / Headline
    hook_text = parsed.get("Hook", "")
    if hook_text and len(hook_text) < 80:
        headline = hook_text
    else:
        headline = topic_title
        
    headline_lines = wrap_text(draw, headline, fonts["title"], usable_width)
    for line in headline_lines:
        draw.text((margin, current_y), line, font=fonts["title"], fill=INK_COLOR)
        bbox = draw.textbbox((0, 0), line, font=fonts["title"])
        current_y += (bbox[3] - bbox[1]) + 15
        
    current_y += 60 # Spacer before boxes
    
    # Callout Boxes (reusing layout logic from diagram generator)
    sections = ["Insight", "Why it matters", "Advaita perspective"]
    available_sections = [s for s in sections if parsed.get(s)]
    
    if available_sections:
        MIN_BOX_HEIGHT = 140
        box_spacing = 40
        
        while available_sections:
            remaining_y = H - current_y - 150 
            total_spacing = box_spacing * (len(available_sections) - 1) if len(available_sections) > 1 else 0
            
            # Guard against zero-division or negative height issues if layout is squished
            if remaining_y <= 0:
                box_height = 0
            else:
                box_height = (remaining_y - total_spacing) // len(available_sections)
            
            if box_height >= MIN_BOX_HEIGHT:
                break
                
            # Drop lower priority sections to make space
            if "Advaita perspective" in available_sections:
                available_sections.remove("Advaita perspective")
            elif "Why it matters" in available_sections:
                available_sections.remove("Why it matters")
            else:
                print("[Warning] Canvas space too constrained; skipping all callout boxes.")
                available_sections = []
                break
        
        if available_sections:
            for section in available_sections:
                box_y1 = current_y + box_height
                draw_rounded_rect(draw, [margin, current_y, W - margin, box_y1], radius=16, fill=TEAL_LIGHT)
                
                inner_pad_x, inner_pad_y = 30, 25
                text_x = margin + inner_pad_x
                text_y = current_y + inner_pad_y
                inner_width = usable_width - (inner_pad_x * 2)
                
                # Inner label drawing removed per user request
                # Text will now render continuously without a section header
                
                body_lines = wrap_text(draw, parsed[section], fonts["body"], inner_width)
                for i, line in enumerate(body_lines):
                    line_bbox = draw.textbbox((0, 0), line, font=fonts["body"])
                    line_h = (line_bbox[3] - line_bbox[1]) + 10
                    
                    if text_y + line_h > box_y1 - inner_pad_y:
                        draw.text((text_x, text_y), line + "...", font=fonts["body"], fill=INK_COLOR)
                        break
                    
                    draw.text((text_x, text_y), line, font=fonts["body"], fill=INK_COLOR)
                    text_y += line_h
                    
                current_y = box_y1 + box_spacing

    # CTA at the bottom
    cta_text = parsed.get("CTA", "")
    if cta_text:
        cta_lines = wrap_text(draw, cta_text, fonts["cta"], usable_width)
        draw.text((margin, H - margin - 40), cta_lines[0], font=fonts["cta"], fill=INDIGO_COLOR)

    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    output_path = os.path.join(output_dir, f"draft_{draft_id}.png")
    img.save(output_path)
    print(f"[Success] Local Card saved to {output_path}")
    return output_path


# ==============================================================================
# FALLBACK GENERATORS (UNSPLASH & CLASSIC)
# ==============================================================================

def refine_search_query(topic_title: str, post_text: str) -> str:
    """Refines an abstract LinkedIn post topic into a concrete Unsplash search query using DeepSeek."""
    api_key = os.environ.get("DEEPSEEK_API_KEY")
    if not api_key:
        return topic_title
        
    url = "https://api.deepseek.com/chat/completions"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}"
    }
    
    excerpt = post_text[:600]
    system_prompt = (
        "Given this LinkedIn post topic and content, generate a single concrete, visual search query "
        "(2-5 words) suitable for finding a relevant professional stock photo. Focus on concrete nouns "
        "— objects, settings, industries — not abstract concepts. Respond with ONLY the search query, "
        "nothing else."
    )
    user_prompt = f"Topic: {topic_title}\n\nContent Excerpt:\n{excerpt}"
    
    payload = {
        "model": "deepseek-chat",
        "max_tokens": 20,
        "temperature": 0.3,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
    }
    
    try:
        resp = requests.post(url, headers=headers, json=payload, timeout=15)
        resp.raise_for_status()
        data = resp.json()
        query = data["choices"][0]["message"]["content"].strip().strip('"\'.,')
        return query if query else topic_title
    except Exception as e:
        print(f"[Warning] DeepSeek refinement failed ({e}). Falling back to raw topic_title.")
        return topic_title

def search_unsplash_photo(query: str) -> bytes | None:
    """Searches Unsplash API and returns the image bytes of the top result."""
    api_key = os.environ.get("UNSPLASH_ACCESS_KEY")
    if not api_key:
        return None
        
    try:
        url = "https://api.unsplash.com/search/photos"
        params = {
            "query": query,
            "orientation": "landscape",
            "content_filter": "high",
            "per_page": 1
        }
        headers = {
            "Authorization": f"Client-ID {api_key}"
        }
        resp = requests.get(url, params=params, headers=headers, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        
        if not data.get("results"):
            return None
            
        img_url = data["results"][0]["urls"]["regular"]
        img_resp = requests.get(img_url, timeout=15)
        img_resp.raise_for_status()
        return img_resp.content
        
    except Exception as e:
        print(f"[Warning] Unsplash search failed or returned no results: {e}")
        return None

def apply_bottom_gradient(img: Image.Image) -> Image.Image:
    """Applies a black gradient to the bottom 60% of the image (max 75% opacity)."""
    W, H = img.size
    gradient = Image.new('L', (1, H))
    
    for y in range(H):
        if y < H * 0.4:
            alpha = 0 
        else:
            progress = (y - (H * 0.4)) / (H * 0.6)
            alpha = int(191 * progress)
        gradient.putpixel((0, y), alpha)
    
    gradient = gradient.resize((W, H))
    overlay = Image.new('RGBA', (W, H), color=(0, 0, 0, 255))
    overlay.putalpha(gradient)
    
    img = img.convert("RGBA")
    return Image.alpha_composite(img, overlay).convert("RGB")

def generate_quote_card(draft_id: int, post_text: str, topic_title: str, output_dir: str = "generated_images") -> str:
    """Fallback generator 1: full-bleed photo quote card."""
    parsed = parse_post(post_text)
    
    query = refine_search_query(topic_title, post_text)
    print(f"[Info] Searching Unsplash for: '{query}'")
    
    photo_bytes = search_unsplash_photo(query)
    
    if not photo_bytes:
        print(f"[Info] No photo available for '{query}'. Falling back to classic text card.")
        return generate_diagram(draft_id, post_text, topic_title, output_dir)
        
    try:
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
            
        fonts, _ = get_fonts()
        base_img = Image.open(io.BytesIO(photo_bytes))
        img = ImageOps.fit(base_img, (1200, 1200), method=Image.Resampling.LANCZOS)
        img = apply_bottom_gradient(img)
        draw = ImageDraw.Draw(img)
        
        W, H = 1200, 1200
        margin = 100
        usable_width = W - (margin * 2)
        
        current_y = 700
        
        hook_text = parsed.get("Hook", "")
        if hook_text and len(hook_text) < 80:
            headline = hook_text
        else:
            headline = topic_title
            
        headline_lines = wrap_text(draw, headline, fonts["title"], usable_width)
        for line in headline_lines:
            draw.text((margin, current_y), line, font=fonts["title"], fill="#FFFFFF")
            bbox = draw.textbbox((0, 0), line, font=fonts["title"])
            current_y += (bbox[3] - bbox[1]) + 15
            
        current_y += 30 
        
        support_text = parsed.get("Why it matters", "") or parsed.get("Advaita perspective", "")
        if support_text:
            support_lines = wrap_text(draw, support_text, fonts["subtitle"], usable_width)
            line = support_lines[0]
            if len(support_lines) > 1:
                line = line + "..."
                
            draw.text((margin, current_y), line, font=fonts["subtitle"], fill="#F5F5F5")
            bbox = draw.textbbox((0, 0), line, font=fonts["subtitle"])
            current_y += (bbox[3] - bbox[1]) + 40
            
        cta_text = parsed.get("CTA", "")
        if cta_text:
            cta_lines = wrap_text(draw, cta_text, fonts["cta"], usable_width)
            draw.text((margin, current_y), cta_lines[0], font=fonts["cta"], fill=INDIGO_COLOR)
            
        output_path = os.path.join(output_dir, f"draft_{draft_id}.png")
        img.save(output_path)
        print(f"[Success] Quote card saved to {output_path}")
        return output_path
        
    except Exception as e:
        print(f"[Error] Failed to render quote card ({e}). Falling back to text card.")
        return generate_diagram(draft_id, post_text, topic_title, output_dir)


def generate_diagram(draft_id: int, post_text: str, topic_title: str, output_dir: str = "generated_images") -> str:
    """Fallback generator 2: text-heavy diagram on solid background."""
    try:
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
            
        parsed = parse_post(post_text)
        fonts, used_paths = get_fonts()
        
        W, H = 1200, 1200
        margin = 100
        usable_width = W - (margin * 2)
        
        img = Image.new("RGB", (W, H), BG_COLOR)
        draw = ImageDraw.Draw(img)
        
        hook_text = parsed.get("Hook", "")
        if hook_text and len(hook_text) < 80:
            headline = hook_text
            subheadline = None
        else:
            headline = topic_title
            subheadline = hook_text if hook_text else None

        current_y = margin
        
        headline_lines = wrap_text(draw, headline, fonts["title"], usable_width)
        for line in headline_lines:
            draw.text((margin, current_y), line, font=fonts["title"], fill=INK_COLOR)
            bbox = draw.textbbox((0, 0), line, font=fonts["title"])
            current_y += (bbox[3] - bbox[1]) + 15
            
        if subheadline:
            current_y += 10
            sub_lines = wrap_text(draw, subheadline, fonts["subtitle"], usable_width)[:3] 
            for line in sub_lines:
                draw.text((margin, current_y), line, font=fonts["subtitle"], fill=INK_COLOR)
                bbox = draw.textbbox((0, 0), line, font=fonts["subtitle"])
                current_y += (bbox[3] - bbox[1]) + 10
                
        current_y += 60 
        
        sections = ["Insight", "Why it matters", "Advaita perspective"]
        available_sections = [s for s in sections if parsed.get(s)]
        
        if available_sections:
            MIN_BOX_HEIGHT = 140
            box_spacing = 40
            
            while available_sections:
                remaining_y = H - current_y - 150 
                total_spacing = box_spacing * (len(available_sections) - 1) if len(available_sections) > 1 else 0
                box_height = (remaining_y - total_spacing) // len(available_sections)
                
                if box_height >= MIN_BOX_HEIGHT:
                    break
                    
                if "Advaita perspective" in available_sections:
                    available_sections.remove("Advaita perspective")
                elif "Why it matters" in available_sections:
                    available_sections.remove("Why it matters")
                else:
                    print("[Warning] Canvas space too constrained; skipping all callout boxes.")
                    available_sections = []
                    break
            
            if available_sections:
                for section in available_sections:
                    box_y1 = current_y + box_height
                    draw_rounded_rect(draw, [margin, current_y, W - margin, box_y1], radius=16, fill=TEAL_LIGHT)
                    
                    inner_pad_x, inner_pad_y = 30, 25
                    text_x = margin + inner_pad_x
                    text_y = current_y + inner_pad_y
                    inner_width = usable_width - (inner_pad_x * 2)
                    
                    # Inner label drawing removed per user request
                    # Text will now render continuously without a section header
                    
                    body_lines = wrap_text(draw, parsed[section], fonts["body"], inner_width)
                    for i, line in enumerate(body_lines):
                        line_bbox = draw.textbbox((0, 0), line, font=fonts["body"])
                        line_h = (line_bbox[3] - line_bbox[1]) + 10
                        
                        if text_y + line_h > box_y1 - inner_pad_y:
                            draw.text((text_x, text_y), line + "...", font=fonts["body"], fill=INK_COLOR)
                            break
                        
                        draw.text((text_x, text_y), line, font=fonts["body"], fill=INK_COLOR)
                        text_y += line_h
                        
                    current_y = box_y1 + box_spacing

        cta_text = parsed.get("CTA", "")
        if cta_text:
            cta_lines = wrap_text(draw, cta_text, fonts["cta"], usable_width)
            draw.text((margin, H - margin - 40), cta_lines[0], font=fonts["cta"], fill=INDIGO_COLOR)

        output_path = os.path.join(output_dir, f"draft_{draft_id}.png")
        img.save(output_path)
        print(f"[Success] Diagram saved to {output_path}")
        return output_path
        
    except Exception as e:
        print(f"[Error] Failed to generate diagram: {e}")
        return ""


def generate_mesh_gradient_background(W, H):
    """Generates a stunning, Apple-style mesh gradient abstract background."""
    bg = Image.new("RGBA", (W, H), (10, 12, 20, 255))
    
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    
    # Top left: deep violet
    draw.ellipse([-400, -400, 800, 800], fill=(80, 40, 150, 180))
    # Bottom right: electric cyan
    draw.ellipse([W - 600, H - 400, W + 400, H + 600], fill=(20, 180, 200, 140))
    # Top right: indigo
    draw.ellipse([W - 400, -300, W + 600, 700], fill=(50, 70, 200, 150))
    
    overlay = overlay.filter(ImageFilter.GaussianBlur(150))
    return Image.alpha_composite(bg, overlay).convert("RGB")

def determine_visual_strategy(topic_title: str, post_text: str) -> dict:
    """Uses DeepSeek to route the post to the best visual engine."""
    api_key = os.environ.get("DEEPSEEK_API_KEY")
    if not api_key:
        return {"format": "hybrid_ai_slide", "color_palette": "Deep Midnight Blue and Cyan"}
        
    url = "https://api.deepseek.com/chat/completions"
    headers = {"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"}
    
    system_prompt = (
        "You are an expert LinkedIn Art Director. Your job is to select the most visually engaging "
        "format for a post.\n\n"
        "Available Formats:\n"
        "1. hybrid_ai_slide: Best for abstract tech concepts, news, or futuristic topics.\n"
        "2. unsplash_quote: Best for personal stories, emotional posts, or real-world physical topics.\n"
        "3. infographic_slide: Best for lists, 'how-to' guides, step-by-step breakdowns, or heavily structured posts.\n\n"
        "You must also select a highly unique, high-end color palette based on the vibe of the post.\n"
        "DO NOT always use blue. Use diverse palettes (e.g., 'Crimson and Slate', 'Neon Purple and Black', 'Mint Green and Charcoal', 'Sunset Orange and Deep Brown').\n"
        "Output ONLY a JSON object with this exact schema, nothing else:\n"
        "{\n"
        "  \"format\": \"<one of the 3 formats above>\",\n"
        "  \"color_palette\": \"<your selected color palette string>\"\n"
        "}"
    )
    user_prompt = f"Topic: {topic_title}\nPost Excerpt: {post_text[:1000]}"
    
    payload = {
        "model": "deepseek-chat",
        "max_tokens": 150,
        "temperature": 0.8,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
    }
    
    try:
        resp = requests.post(url, headers=headers, json=payload, timeout=15)
        resp.raise_for_status()
        content = resp.json()["choices"][0]["message"]["content"].strip()
        if content.startswith("```json"):
            content = content[7:-3]
        elif content.startswith("```"):
            content = content[3:-3]
        return json.loads(content)
    except Exception as e:
        print(f"[Strategy Router Error] {e}")
        return {"format": "hybrid_ai_slide", "color_palette": "Deep Midnight Blue and Cyan"}

def extract_3_points(topic_title: str, post_text: str) -> list:
    """Uses DeepSeek to extract exactly 3 concise bullet points."""
    api_key = os.environ.get("DEEPSEEK_API_KEY")
    if not api_key:
        return ["Point 1", "Point 2", "Point 3"]
        
    url = "https://api.deepseek.com/chat/completions"
    headers = {"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"}
    system_prompt = (
        "You are an expert editor. Extract exactly 3 concise bullet points (max 10 words each) "
        "that summarize the core value of this post. Output ONLY a JSON array of 3 strings."
    )
    user_prompt = f"Topic: {topic_title}\nPost Excerpt: {post_text[:1000]}"
    payload = {
        "model": "deepseek-chat", "max_tokens": 150, "temperature": 0.3,
        "messages": [{"role": "system", "content": system_prompt}, {"role": "user", "content": user_prompt}]
    }
    try:
        resp = requests.post(url, headers=headers, json=payload, timeout=15)
        content = resp.json()["choices"][0]["message"]["content"].strip()
        if content.startswith("```json"): content = content[7:-3]
        elif content.startswith("```"): content = content[3:-3]
        pts = json.loads(content)
        if len(pts) != 3: pts = (pts + ["", "", ""])[:3]
        return pts
    except:
        return ["Extracted Point 1", "Extracted Point 2", "Extracted Point 3"]

def draw_glassmorphic_rect(draw, xy, radius, fill_color, stroke_color):
    """Draws a rounded rectangle with a border to simulate glassmorphism."""
    draw.rounded_rectangle(xy, radius=radius, fill=fill_color)
    draw.rounded_rectangle(xy, radius=radius, outline=stroke_color, width=2)


def generate_dynamic_image_prompt(topic_title: str, palette: str) -> str:
    """Generates a highly specific, cinematic image prompt for Pollinations AI."""
    api_key = os.environ.get("DEEPSEEK_API_KEY")
    if not api_key:
        return f"A highly professional, cinematic, hyper-realistic photography representing: {topic_title}. NO TEXT. {palette} color grading."
    
    url = "https://api.deepseek.com/chat/completions"
    headers = {"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"}
    system_prompt = (
        "You are an expert AI image prompt engineer. Write a highly descriptive, cinematic, "
        "hyper-realistic midjourney-style prompt for a LinkedIn post background image. "
        "It MUST NOT contain any text, words, or letters. "
        f"It must strictly use the color palette: {palette}. "
        "Keep it under 400 characters. DO NOT wrap in quotes."
    )
    payload = {
        "model": "deepseek-chat", "max_tokens": 100, "temperature": 0.7,
        "messages": [{"role": "system", "content": system_prompt}, {"role": "user", "content": f"Topic: {topic_title}"}]
    }
    try:
        resp = requests.post(url, headers=headers, json=payload, timeout=15)
        return resp.json()["choices"][0]["message"]["content"].strip()
    except:
        return f"A highly professional, cinematic, hyper-realistic photography representing: {topic_title}. NO TEXT. {palette} color grading."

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

def generate_unsplash_quote(draft_id: int, gist_text: str, topic_title: str, palette: str, output_dir: str = "generated_images") -> str:
    """Uses Pollinations with a dynamic prompt to fetch a photo, then overlays the quote."""
    os.makedirs(output_dir, exist_ok=True)
    prompt = generate_dynamic_image_prompt(topic_title, palette)
    url = f'https://image.pollinations.ai/prompt/{urllib.parse.quote(prompt)}?width=1200&height=1200&nologo=true&model=flux&seed={random.randint(1,1000000)}'
    
    try:
        r = requests.get(url, timeout=30)
        bg = Image.open(io.BytesIO(r.content)).convert("RGBA")
        bg = bg.resize((1200, 1200), Image.Resampling.LANCZOS)
    except:
        return generate_local_card(draft_id, gist_text, topic_title, "", output_dir=output_dir)
    
    W, H = bg.size
    overlay = Image.new("RGBA", (W, H), (10, 15, 26, 170))
    bg = Image.alpha_composite(bg, overlay)
    
    draw = ImageDraw.Draw(bg)
    fonts, _ = get_fonts()
    font_large = fonts["title"]
    
    # Wrap text cleanly using exact pixel widths
    lines = wrap_text_pixel_width(gist_text, font_large, W - 160)
    
    y_text = H // 2 - (len(lines) * 60)
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font_large)
        w = bbox[2] - bbox[0]
        draw.text(((W - w) / 2, y_text), line, font=font_large, fill="#FFFFFF")
        y_text += 110
        
    out_path = os.path.join(output_dir, f"draft_{draft_id}.png")
    bg.convert("RGB").save(out_path)
    print(f"[Success] Photo Quote saved to {out_path}")
    return out_path

def generate_infographic_slide(draft_id: int, topic_title: str, post_text: str, palette: str, output_dir: str = "generated_images") -> str:
    """Uses Pollinations to generate a blank gradient, then draws 3 points on it."""
    os.makedirs(output_dir, exist_ok=True)
    prompt = f"A completely blank, empty, dark gradient background using the color palette: {palette}. Absolutely no text, no shapes, just a highly professional minimalist empty gradient."
    url = f'https://image.pollinations.ai/prompt/{urllib.parse.quote(prompt)}?width=1200&height=1200&nologo=true&model=flux&seed={random.randint(1,1000000)}'
    
    try:
        r = requests.get(url, timeout=30)
        bg = Image.open(io.BytesIO(r.content)).convert("RGBA")
        bg = bg.resize((1200, 1200), Image.Resampling.LANCZOS)
    except:
        return generate_local_card(draft_id, post_text, topic_title, "", output_dir=output_dir)
        
    points = extract_3_points(topic_title, post_text)
    W, H = bg.size
    draw = ImageDraw.Draw(bg)
    fonts, _ = get_fonts()
    font_large = fonts["title"]
    font_small = fonts["body"]
    
    title_box = draw.textbbox((0,0), topic_title.upper(), font=font_large)
    draw.text(((W - (title_box[2]-title_box[0]))/2, 100), topic_title.upper(), font=font_large, fill="#FFFFFF")
    
    y_start = 350
    box_height = 200
    for i, pt in enumerate(points):
        draw_glassmorphic_rect(draw, [100, y_start, W-100, y_start+box_height], 20, (255, 255, 255, 20), (255, 255, 255, 60))
        draw.text((150, y_start + 60), f"0{i+1}", font=font_large, fill="#2DD4BF")
        
        lines = wrap_text_pixel_width(pt, font_small, W - 450)
        ty = y_start + 60
        for line in lines:
            draw.text((300, ty), line, font=font_small, fill="#FFFFFF")
            ty += 50
        y_start += box_height + 50
        
    out_path = os.path.join(output_dir, f"draft_{draft_id}.png")
    bg.convert("RGB").save(out_path)
    print(f"[Success] Infographic saved to {out_path}")
    return out_path

def generate_hybrid_ai_slide(draft_id: int, gist_text: str, topic_title: str, palette: str, output_dir: str = "generated_images") -> str:
    """Uses Pollinations to generate a conceptual image, then overlays glassmorphic text."""
    os.makedirs(output_dir, exist_ok=True)
    prompt = generate_dynamic_image_prompt(topic_title, palette)
    url = f'https://image.pollinations.ai/prompt/{urllib.parse.quote(prompt)}?width=1200&height=1200&nologo=true&model=flux&seed={random.randint(1,1000000)}'
    
    try:
        r = requests.get(url, timeout=30)
        bg = Image.open(io.BytesIO(r.content)).convert("RGBA")
        bg = bg.resize((1200, 1200), Image.Resampling.LANCZOS)
    except:
        return generate_local_card(draft_id, gist_text, topic_title, "", output_dir=output_dir)
        
    W, H = bg.size
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 100))
    bg = Image.alpha_composite(bg, overlay)
    draw = ImageDraw.Draw(bg)
    
    fonts, _ = get_fonts()
    font_large = fonts["title"]
    
    # Wrap text robustly for exactly 1000px inside the glassmorphic box (which is 1040px wide)
    lines = wrap_text_pixel_width(gist_text, font_large, 1000)
    
    box_h = len(lines) * 100 + 100
    y_start = H - box_h - 100
    
    draw_glassmorphic_rect(draw, [80, y_start, W-80, y_start + box_h], 30, (10, 15, 26, 200), (255, 255, 255, 40))
    
    ty = y_start + 50
    for line in lines:
        bbox = draw.textbbox((0,0), line, font=font_large)
        w = bbox[2] - bbox[0]
        draw.text(((W - w) / 2, ty), line, font=font_large, fill="#FFFFFF")
        ty += 100
        
    out_path = os.path.join(output_dir, f"draft_{draft_id}.png")
    bg.convert("RGB").save(out_path)
    print(f"[Success] Hybrid AI Slide saved to {out_path}")
    return out_path

def generate_gist_poster(draft_id: int, gist_text: str, topic_title: str, post_text: str = "", output_dir: str = "generated_images") -> str:
    """Master Router: Chooses and runs the best visual engine based on post content."""
    try:
        print(f"Routing visual strategy for: {topic_title}")
        strategy = determine_visual_strategy(topic_title, post_text)
        fmt = strategy.get("format", "hybrid_ai_slide")
        palette = strategy.get("color_palette", "Deep Midnight Blue")
        print(f"Selected Engine: {fmt} | Palette: {palette}")
        
        if fmt == "unsplash_quote":
            return generate_unsplash_quote(draft_id, gist_text, topic_title, palette, output_dir)
        elif fmt == "infographic_slide":
            return generate_infographic_slide(draft_id, topic_title, post_text, palette, output_dir)
        else:
            return generate_hybrid_ai_slide(draft_id, gist_text, topic_title, palette, output_dir)
            
    except Exception as e:
        print(f"[Error] Failed to generate poster: {e}")
        return f"ERROR: {e}"

# ==============================================================================
# TESTS & CLI
# ==============================================================================

def run_tests():
    """Runs test cases against hardcoded examples."""
    print("Running diagram_generator tests... (Mode: Local Branded Card)")
    
    test_1 = '''Hook: AI isn't coming for your job, but someone using AI is.
Insight: Efficiency gains are compounding faster than structural org changes can keep up.
Why it matters: Companies that delay AI adoption aren't just losing time; they are permanently losing their compounding productivity curves.
Advaita perspective: We view AI integration as an organizational muscle. You have to tear it slightly to build it, starting with small, high-leverage workflows.
CTA: Is your team building AI muscle? Let's talk.'''
    
    test_2 = '''Hook: The real cost of legacy tech.
Insight: Maintenance budgets are devouring innovation budgets across Fortune 500s.
Why it matters: When 80% of budget goes to keeping lights on, you can't build the next big thing.
Advaita perspective: Sunsetting legacy systems is painful but necessary for survival.
CTA: Audit your tech debt today.'''

    test_3 = '''Hook: Stop leaving money on the table with manual HR parsing.
Insight: We saved $439,000 in operational overhead this quarter by routing standard resumes through a basic LLM filter.
Why it matters: Most teams think AI requires a massive transformation. It doesn't. 
Advaita perspective: The biggest wins right now are in the most boring, repeatable tasks.
CTA: Message me for the script.'''

    generate_local_card(101, test_1, "AI Adoption Curves", "AI News", "generated_images")
    generate_local_card(102, test_2, "Legacy Tech Debt", "Business Use Case", "generated_images")
    generate_local_card(103, test_3, "HR Automation ROI", "Case Study", "generated_images")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate branded infographics for LinkedIn posts.")
    parser.add_argument("--draft-id", type=int, help="Draft ID for output filename")
    parser.add_argument("--post-text", type=str, help="Raw post text containing labels")
    parser.add_argument("--title", type=str, help="Topic title")
    parser.add_argument("--pillar", type=str, default="", help="Content Pillar for icon selection")
    parser.add_argument("--run-tests", action="store_true", help="Run hardcoded tests")
    
    # Fallback flags
    parser.add_argument("--unsplash", action="store_true", help="Force the Unsplash photo quote-card layout")
    parser.add_argument("--classic", action="store_true", help="Force the classic text-card layout")
    
    args = parser.parse_args()
    
    if args.run_tests:
        run_tests()
    elif args.draft_id and args.post_text and args.title:
        if args.classic:
            generate_diagram(args.draft_id, args.post_text, args.title)
        elif args.unsplash:
            generate_quote_card(args.draft_id, args.post_text, args.title)
        else:
            generate_local_card(args.draft_id, args.post_text, args.title, args.pillar)
    else:
        print("Provide --run-tests OR --draft-id, --post-text, and --title.")
