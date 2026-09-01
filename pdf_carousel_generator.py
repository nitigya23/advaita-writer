"""
pdf_carousel_generator.py
-------------------------
Generates Clean, Big-Typography Executive LinkedIn PDF Carousels.
Features:
- Slide 1: Fully Populated Inner Container Box with Large 32px Typography & Balanced Padding
- Slide 4: Stacked Vertical Layout to Guarantee ZERO Overwritten Text
- Footer: Clean "SWIPE FOR DETAILS ->" Arrow text with ZERO Box Symbols
"""

import os
from PIL import Image, ImageDraw, ImageFont
import hero_statement_generator

def get_fonts():
    return {
        "title": hero_statement_generator.get_font_by_path("C:/Windows/Fonts/segoeuib.ttf", 52),
        "subtitle": hero_statement_generator.get_font_by_path("C:/Windows/Fonts/segoeui.ttf", 26),
        "heading": hero_statement_generator.get_font_by_path("C:/Windows/Fonts/segoeuib.ttf", 30),
        "bullet": hero_statement_generator.get_font_by_path("C:/Windows/Fonts/segoeuib.ttf", 28),
        "body": hero_statement_generator.get_font_by_path("C:/Windows/Fonts/segoeui.ttf", 24),
        "mono": hero_statement_generator.get_font_by_path("C:/Windows/Fonts/consola.ttf", 22),
        "small": hero_statement_generator.get_font_by_path("C:/Windows/Fonts/segoeuib.ttf", 19),
        "big_metric": hero_statement_generator.get_font_by_path("C:/Windows/Fonts/segoeuib.ttf", 50),
    }

def draw_header_footer(draw, W, H, slide_num, total_slides, fonts, accent_rgb=(181, 23, 158)):
    # Header
    draw.text((60, 48), "ADVAITA CODE  |  AI ARCHITECTURE", font=fonts["small"], fill=(220, 180, 255))
    draw.text((W - 160, 48), f"SLIDE {slide_num}/{total_slides}", font=fonts["small"], fill=(180, 140, 220))
    draw.line([60, 85, W - 60, 85], fill=(90, 45, 100), width=1)

    # Footer
    draw.line([60, H - 70, W - 60, H - 70], fill=(90, 45, 100), width=1)
    draw.text((60, H - 48), "advaitacode.com", font=fonts["small"], fill=(180, 140, 220))
    
    # Clean Arrow (No Box Symbol)
    if slide_num < total_slides:
        draw.text((W - 275, H - 48), "SWIPE FOR DETAILS ->", font=fonts["small"], fill=accent_rgb)
    else:
        draw.text((W - 285, H - 48), "JOIN DISCUSSION v", font=fonts["small"], fill=(0, 240, 255))

def render_slide_1(bg_rgb=(48, 25, 52), accent_rgb=(181, 23, 158)):
    W, H = 1080, 1080
    img = Image.new("RGBA", (W, H), bg_rgb + (255,))
    draw = ImageDraw.Draw(img)
    fonts = get_fonts()

    draw_header_footer(draw, W, H, 1, 5, fonts, accent_rgb)

    # Big Title
    title = "Why 90% of AI Agents Fail in Production"
    usable_w = 940
    t_lines = hero_statement_generator.wrap_text_pixel_width(title, fonts["title"], usable_w)[:2]
    cy = 120
    for l in t_lines:
        draw.text((60, cy), l, font=fonts["title"], fill=(255, 255, 255))
        cy += 65

    draw.text((60, cy + 10), "And how top 1% engineering teams achieve 99.9% uptime.", font=fonts["subtitle"], fill=(220, 190, 245))

    # Inner Container Box (Fills up completely with large text & metrics)
    by = cy + 65
    bh = 580
    draw.rounded_rectangle([60, by, W - 60, by + bh], radius=18, fill=(66, 26, 71), outline=accent_rgb, width=3)

    ty = by + 40
    draw.text((95, ty), "THE UNCONSTRAINED PROMPT FLAW", font=fonts["heading"], fill=(255, 120, 140))
    
    bullets = [
        "1. Raw LLM chains quiet-fail when upstream schemas drift.",
        "2. Unconstrained retries inflate token latency by 8x.",
        "3. Cloud compute costs burn thousands in overnight API retries.",
        "4. Solution: The 3-Layer Deterministic Agent Architecture Pattern."
    ]
    ty += 65
    for b in bullets:
        lines = hero_statement_generator.wrap_text_pixel_width(b, fonts["bullet"], 870)
        for l in lines:
            draw.text((95, ty), l, font=fonts["bullet"], fill=(255, 255, 255))
            ty += 42
        ty += 16

    # Bottom Highlight Pill inside Slide 1 Box
    draw.rounded_rectangle([95, ty + 10, W - 95, ty + 68], radius=12, fill=(25, 75, 65), outline=(0, 255, 180), width=2)
    draw.text((115, ty + 24), "IMPACT: Uptime increases from 91.2% -> 99.94% in production.", font=fonts["small"], fill=(0, 255, 180))

    return img


def render_slide_2(bg_rgb=(48, 25, 52), accent_rgb=(181, 23, 158)):
    W, H = 1080, 1080
    img = Image.new("RGBA", (W, H), bg_rgb + (255,))
    draw = ImageDraw.Draw(img)
    fonts = get_fonts()

    draw_header_footer(draw, W, H, 2, 5, fonts, accent_rgb)

    draw.text((60, 120), "Layer 1: Schema Validation", font=fonts["title"], fill=(255, 255, 255))
    draw.text((60, 190), "Enforce strict Pydantic binary contracts before business logic.", font=fonts["subtitle"], fill=(220, 190, 245))

    # Code Box
    by = 260
    bh = 240
    draw.rounded_rectangle([60, by, W - 60, by + bh], radius=16, fill=(35, 15, 42), outline=accent_rgb, width=2)
    draw.rounded_rectangle([60, by, W - 60, by + 45], radius=16, fill=(60, 25, 72))
    draw.rectangle([60, by + 40, W - 60, by + 45], fill=(60, 25, 72))
    draw.text((90, by + 12), "schema_guardrail.py  |  PRODUCTION CODE DIFF", font=fonts["small"], fill=(220, 180, 255))

    cy = by + 65
    draw.rectangle([68, cy, W - 68, cy + 45], fill=(80, 20, 35))
    draw.text((90, cy + 10), "- raw_payload = llm.generate()  # 14% parse failure", font=fonts["mono"], fill=(255, 140, 160))

    cy += 58
    draw.rectangle([68, cy, W - 68, cy + 45], fill=(15, 65, 50))
    draw.text((90, cy + 10), "+ valid = AgentSchema.model_validate_json(raw)", font=fonts["mono"], fill=(0, 255, 180))

    # Big Impact Metric Box
    by = 540
    bh = 380
    draw.rounded_rectangle([60, by, W - 60, by + bh], radius=18, fill=(25, 75, 65), outline=(0, 255, 180), width=3)
    draw.text((95, by + 35), "PRODUCTION BENCHMARK METRICS", font=fonts["heading"], fill=(0, 255, 180))
    
    draw.text((95, by + 90), "Parse Failures: 14% -> 0.08%", font=fonts["big_metric"], fill=(255, 255, 255))
    
    b_items = [
        "• Catches malformed JSON payloads in <2ms before DB mutations.",
        "• Guarantees 100% compliant data structures before downstream APIs.",
        "• Eliminates silent data corruption in production databases."
    ]
    by_t = by + 175
    for item in b_items:
        draw.text((95, by_t), item, font=fonts["body"], fill=(220, 245, 235))
        by_t += 42

    return img


def render_slide_3(bg_rgb=(48, 25, 52), accent_rgb=(181, 23, 158)):
    W, H = 1080, 1080
    img = Image.new("RGBA", (W, H), bg_rgb + (255,))
    draw = ImageDraw.Draw(img)
    fonts = get_fonts()

    draw_header_footer(draw, W, H, 3, 5, fonts, accent_rgb)

    draw.text((60, 120), "Layer 2: Intent Model Router", font=fonts["title"], fill=(255, 255, 255))
    draw.text((60, 190), "Dynamic token routing cuts LLM inference costs by 3.6x.", font=fonts["subtitle"], fill=(220, 190, 245))

    # 2 Big Cards Side by Side
    cy = 265
    cw = 460
    ch = 300
    
    # Route 80%
    draw.rounded_rectangle([60, cy, 60 + cw, cy + ch], radius=16, fill=(20, 65, 55), outline=(0, 255, 180), width=3)
    draw.text((85, cy + 30), "80% Traffic", font=fonts["big_metric"], fill=(0, 255, 180))
    draw.text((85, cy + 105), "Fast 8B Models", font=fonts["heading"], fill=(255, 255, 255))
    draw.text((85, cy + 155), "$0.05 / M Tokens", font=fonts["mono"], fill=(200, 255, 220))
    draw.text((85, cy + 215), "Intent & Formatting", font=fonts["subtitle"], fill=(200, 235, 225))

    # Route 20%
    cx2 = 60 + cw + 40
    draw.rounded_rectangle([cx2, cy, cx2 + cw, cy + ch], radius=16, fill=(75, 25, 45), outline=(255, 100, 140), width=3)
    draw.text((cx2 + 25, cy + 30), "20% Traffic", font=fonts["big_metric"], fill=(255, 120, 150))
    draw.text((cx2 + 25, cy + 105), "GPT-4o / Claude", font=fonts["heading"], fill=(255, 255, 255))
    draw.text((cx2 + 25, cy + 155), "$3.00 / M Tokens", font=fonts["mono"], fill=(255, 200, 210))
    draw.text((cx2 + 25, cy + 215), "Complex Reasoning", font=fonts["subtitle"], fill=(240, 210, 220))

    # Big Result Box
    by = 600
    bh = 330
    draw.rounded_rectangle([60, by, W - 60, by + bh], radius=18, fill=(66, 26, 71), outline=accent_rgb, width=3)
    draw.text((95, by + 35), "RESULT: 3.6x COST DROP + 64% FASTER", font=fonts["heading"], fill=(0, 240, 255))
    
    r_items = [
        "• 15ms classifier routes routine requests away from expensive models.",
        "• Average query latency drops from 2.4s -> 0.8s across all users.",
        "• Maintains 99.8% output accuracy compared to single-model setups."
    ]
    ry = by + 95
    for item in r_items:
        draw.text((95, ry), item, font=fonts["body"], fill=(245, 235, 255))
        ry += 45

    return img


def render_slide_4(bg_rgb=(48, 25, 52), accent_rgb=(181, 23, 158)):
    W, H = 1080, 1080
    img = Image.new("RGBA", (W, H), bg_rgb + (255,))
    draw = ImageDraw.Draw(img)
    fonts = get_fonts()

    draw_header_footer(draw, W, H, 4, 5, fonts, accent_rgb)

    draw.text((60, 120), "Layer 3: Circuit Breakers", font=fonts["title"], fill=(255, 255, 255))
    draw.text((60, 190), "Self-healing state machines replace infinite LLM retry loops.", font=fonts["subtitle"], fill=(220, 190, 245))

    # Clean Stacked Layout Container (ZERO Overwritten Text!)
    by = 265
    bh = 660
    draw.rounded_rectangle([60, by, W - 60, by + bh], radius=18, fill=(66, 26, 71), outline=accent_rgb, width=3)

    ty = by + 40
    draw.text((95, ty), "ENTERPRISE RESILIENCE GUARANTEES", font=fonts["heading"], fill=(0, 240, 255))

    points = [
        ("• Rate-Limit Isolation", "Shifts traffic instantly if primary API throttles."),
        ("• Bounded Retries (Max 2)", "Prevents infinite loops and runaway API bills."),
        ("• Safe Degraded Fallbacks", "Returns cached structure instead of 500 crashes."),
        ("• 99.94% Production Uptime", "Validated across 2.4M monthly execution steps.")
    ]
    ty += 60
    for p_title, p_desc in points:
        draw.text((95, ty), p_title, font=fonts["heading"], fill=(255, 215, 100))
        ty += 38
        draw.text((95, ty), p_desc, font=fonts["body"], fill=(240, 230, 255))
        ty += 58

    return img


def render_slide_5(bg_rgb=(48, 25, 52), accent_rgb=(181, 23, 158)):
    W, H = 1080, 1080
    img = Image.new("RGBA", (W, H), bg_rgb + (255,))
    draw = ImageDraw.Draw(img)
    fonts = get_fonts()

    draw_header_footer(draw, W, H, 5, 5, fonts, accent_rgb)

    draw.text((60, 120), "Stop Prompting. Start Architecting.", font=fonts["title"], fill=(255, 255, 255))
    draw.text((60, 190), "The winning move in 2026 is software architecture around models.", font=fonts["subtitle"], fill=(220, 190, 245))

    # Discussion Box
    by = 265
    bh = 660
    draw.rounded_rectangle([60, by, W - 60, by + bh], radius=18, fill=(25, 75, 65), outline=(0, 255, 180), width=3)

    ty = by + 45
    draw.text((95, ty), "JOIN THE ARCHITECTURE DISCUSSION", font=fonts["heading"], fill=(0, 255, 180))

    ty += 65
    draw.text((95, ty), "Quick Question for CTOs, VPs of Eng & Architects:", font=fonts["heading"], fill=(255, 255, 255))
    
    opts = [
        "1. Hard Pydantic / JSON Schema Validation",
        "2. Dynamic Intent Gateway Model Routing",
        "3. Deterministic Circuit Breaker State Machines"
    ]
    ty += 65
    for opt in opts:
        draw.text((95, ty), opt, font=fonts["heading"], fill=(255, 215, 100))
        ty += 60

    ty += 40
    draw.text((95, ty), "Drop your architecture setup in the comments below!", font=fonts["body"], fill=(235, 255, 250))

    return img


def create_3layer_carousel_pdf(output_path="3layer_agent_carousel.pdf"):
    slides = [
        render_slide_1(),
        render_slide_2(),
        render_slide_3(),
        render_slide_4(),
        render_slide_5()
    ]
    images = [s.convert("RGB") for s in slides]
    images[0].save(output_path, "PDF", save_all=True, append_images=images[1:])
    print(f"[Success] Clean Big-Typography PDF Carousel saved to {output_path}")
    return output_path

if __name__ == "__main__":
    create_3layer_carousel_pdf()
