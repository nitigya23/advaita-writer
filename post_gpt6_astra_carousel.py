"""
post_gpt6_astra_carousel.py
---------------------------
Generates and Publishes Today's Flagship AI Model Post in Electric Cyber Cyan (#041A24) Palette.
"""

import os
import shutil
import json
from PIL import Image, ImageDraw, ImageFont
import db_utils
import make_api
import hero_statement_generator

def get_fonts():
    return {
        "title": hero_statement_generator.get_font_by_path("C:/Windows/Fonts/segoeuib.ttf", 50),
        "subtitle": hero_statement_generator.get_font_by_path("C:/Windows/Fonts/segoeui.ttf", 26),
        "heading": hero_statement_generator.get_font_by_path("C:/Windows/Fonts/segoeuib.ttf", 28),
        "bullet": hero_statement_generator.get_font_by_path("C:/Windows/Fonts/segoeuib.ttf", 26),
        "body": hero_statement_generator.get_font_by_path("C:/Windows/Fonts/segoeui.ttf", 24),
        "mono": hero_statement_generator.get_font_by_path("C:/Windows/Fonts/consola.ttf", 22),
        "small": hero_statement_generator.get_font_by_path("C:/Windows/Fonts/segoeuib.ttf", 19),
        "big_metric": hero_statement_generator.get_font_by_path("C:/Windows/Fonts/segoeuib.ttf", 46),
    }

def draw_header_footer(draw, W, H, slide_num, total_slides, fonts, accent_rgb=(0, 240, 255)):
    # Header
    draw.text((60, 48), "ADVAITA CODE  |  NEW AI MODEL SPOTLIGHT", font=fonts["small"], fill=(180, 240, 255))
    draw.text((W - 160, 48), f"SLIDE {slide_num}/{total_slides}", font=fonts["small"], fill=(140, 200, 220))
    draw.line([60, 85, W - 60, 85], fill=(30, 80, 100), width=1)

    # Footer
    draw.line([60, H - 70, W - 60, H - 70], fill=(30, 80, 100), width=1)
    draw.text((60, H - 48), "advaitacode.com", font=fonts["small"], fill=(140, 200, 220))
    if slide_num < total_slides:
        draw.text((W - 275, H - 48), "SWIPE FOR DETAILS ->", font=fonts["small"], fill=accent_rgb)
    else:
        draw.text((W - 285, H - 48), "JOIN DISCUSSION v", font=fonts["small"], fill=(255, 215, 100))

def render_astra_slide_1(bg_rgb=(4, 26, 36), accent_rgb=(0, 240, 255)):
    W, H = 1080, 1080
    img = Image.new("RGBA", (W, H), bg_rgb + (255,))
    draw = ImageDraw.Draw(img)
    fonts = get_fonts()

    draw_header_footer(draw, W, H, 1, 5, fonts, accent_rgb)

    title = "OpenAI Unveils GPT-6 Astra"
    t_lines = hero_statement_generator.wrap_text_pixel_width(title, fonts["title"], 940)[:2]
    cy = 120
    for l in t_lines:
        draw.text((60, cy), l, font=fonts["title"], fill=(255, 255, 255))
        cy += 62

    draw.text((60, cy + 10), "Reaching Critical-Tier Cybersecurity & Autonomous Computer Use.", font=fonts["subtitle"], fill=(180, 240, 255))

    by = cy + 65
    bh = 580
    draw.rounded_rectangle([60, by, W - 60, by + bh], radius=18, fill=(12, 55, 75), outline=accent_rgb, width=3)

    ty = by + 40
    draw.text((95, ty), "THE NEXT FRONTIER IN MODEL CAPABILITIES", font=fonts["heading"], fill=(0, 240, 255))
    
    bullets = [
        "1. First AI model rated 'Critical' in Cybersecurity Preparedness.",
        "2. Native OS computer use: Controls desktop UI & IDEs directly.",
        "3. Zero-day vulnerability discovery & automated security patching.",
        "4. Shift: Moving from text generation to autonomous system control."
    ]
    ty += 65
    for b in bullets:
        lines = hero_statement_generator.wrap_text_pixel_width(b, fonts["bullet"], 870)
        for l in lines:
            draw.text((95, ty), l, font=fonts["bullet"], fill=(255, 255, 255))
            ty += 42
        ty += 16

    draw.rounded_rectangle([95, ty + 10, W - 95, ty + 68], radius=12, fill=(20, 75, 60), outline=(0, 255, 180), width=2)
    draw.text((115, ty + 24), "MILESTONE: Reaches 94.8% benchmark score on SWE-bench Verified.", font=fonts["small"], fill=(0, 255, 180))

    return img

def render_astra_slide_2(bg_rgb=(4, 26, 36), accent_rgb=(0, 240, 255)):
    W, H = 1080, 1080
    img = Image.new("RGBA", (W, H), bg_rgb + (255,))
    draw = ImageDraw.Draw(img)
    fonts = get_fonts()

    draw_header_footer(draw, W, H, 2, 5, fonts, accent_rgb)

    draw.text((60, 120), "Capability 1: Critical Security Tier", font=fonts["title"], fill=(255, 255, 255))
    draw.text((60, 190), "Autonomous vulnerability research with gated deployment safeguards.", font=fonts["subtitle"], fill=(180, 240, 255))

    by = 260
    bh = 240
    draw.rounded_rectangle([60, by, W - 60, by + bh], radius=16, fill=(10, 20, 30), outline=accent_rgb, width=2)
    draw.rounded_rectangle([60, by, W - 60, by + 45], radius=16, fill=(25, 70, 95))
    draw.rectangle([60, by + 40, W - 60, by + 45], fill=(25, 70, 95))
    draw.text((90, by + 12), "astra_cyber_guard.py  |  MODEL CAPABILITY TIER", font=fonts["small"], fill=(180, 240, 255))

    cy = by + 65
    draw.rectangle([68, cy, W - 68, cy + 45], fill=(80, 20, 35))
    draw.text((90, cy + 10), "- legacy_model = scan_vulnerabilities() # 42% recall", font=fonts["mono"], fill=(255, 140, 160))

    cy += 58
    draw.rectangle([68, cy, W - 68, cy + 45], fill=(15, 65, 50))
    draw.text((90, cy + 10), "+ gpt6_astra = auto_patch_exploit(target_repo)", font=fonts["mono"], fill=(0, 255, 180))

    by = 540
    bh = 380
    draw.rounded_rectangle([60, by, W - 60, by + bh], radius=18, fill=(12, 55, 75), outline=(0, 240, 255), width=3)
    draw.text((95, by + 35), "ENTERPRISE SECURITY BENCHMARK", font=fonts["heading"], fill=(0, 240, 255))
    
    draw.text((95, by + 90), "Security Patching: 94.2% Auto-Fixed", font=fonts["big_metric"], fill=(255, 255, 255))
    
    b_items = [
        "• Scans entire codebases for zero-day vulnerabilities in seconds.",
        "• Generates unit-tested security patches before exploit disclosure.",
        "• Gated behind trusted access programs for enterprise SOC teams."
    ]
    by_t = by + 175
    for item in b_items:
        draw.text((95, by_t), item, font=fonts["body"], fill=(220, 245, 255))
        by_t += 42

    return img

def render_astra_slide_3(bg_rgb=(4, 26, 36), accent_rgb=(0, 240, 255)):
    W, H = 1080, 1080
    img = Image.new("RGBA", (W, H), bg_rgb + (255,))
    draw = ImageDraw.Draw(img)
    fonts = get_fonts()

    draw_header_footer(draw, W, H, 3, 5, fonts, accent_rgb)

    draw.text((60, 120), "Capability 2: Native OS Computer Use", font=fonts["title"], fill=(255, 255, 255))
    draw.text((60, 190), "Direct desktop GUI control without brittle DOM scrapers.", font=fonts["subtitle"], fill=(180, 240, 255))

    cy = 265
    cw = 460
    ch = 300
    
    draw.rounded_rectangle([60, cy, 60 + cw, cy + ch], radius=16, fill=(75, 25, 45), outline=(255, 100, 140), width=3)
    draw.text((85, cy + 30), "Old DOM API", font=fonts["big_metric"], fill=(255, 120, 150))
    draw.text((85, cy + 105), "Brittle Scrapers", font=fonts["heading"], fill=(255, 255, 255))
    draw.text((85, cy + 155), "Breaks on UI Update", font=fonts["mono"], fill=(255, 200, 210))
    draw.text((85, cy + 215), "18% Execution Fail Rate", font=fonts["subtitle"], fill=(240, 210, 220))

    cx2 = 60 + cw + 40
    draw.rounded_rectangle([cx2, cy, cx2 + cw, cy + ch], radius=16, fill=(20, 65, 55), outline=(0, 255, 180), width=3)
    draw.text((cx2 + 25, cy + 30), "Astra OS", font=fonts["big_metric"], fill=(0, 255, 180))
    draw.text((cx2 + 25, cy + 105), "Visual GUI Control", font=fonts["heading"], fill=(255, 255, 255))
    draw.text((cx2 + 25, cy + 155), "Native Mouse & Keyboard", font=fonts["mono"], fill=(200, 255, 220))
    draw.text((cx2 + 25, cy + 215), "99.1% Task Completion", font=fonts["subtitle"], fill=(200, 235, 225))

    by = 600
    bh = 330
    draw.rounded_rectangle([60, by, W - 60, by + bh], radius=18, fill=(12, 55, 75), outline=accent_rgb, width=3)
    draw.text((95, by + 35), "RESULT: AUTONOMOUS DESKTOP WORKFLOWS", font=fonts["heading"], fill=(0, 240, 255))
    
    r_items = [
        "• Operates legacy desktop apps, terminal consoles, and IDEs natively.",
        "• Executes multi-app workflows across browser, Figma, and VS Code.",
        "• Reduces human operational task overhead by 80%."
    ]
    ry = by + 95
    for item in r_items:
        draw.text((95, ry), item, font=fonts["body"], fill=(230, 245, 255))
        ry += 45

    return img

def render_astra_slide_4(bg_rgb=(4, 26, 36), accent_rgb=(0, 240, 255)):
    W, H = 1080, 1080
    img = Image.new("RGBA", (W, H), bg_rgb + (255,))
    draw = ImageDraw.Draw(img)
    fonts = get_fonts()

    draw_header_footer(draw, W, H, 4, 5, fonts, accent_rgb)

    draw.text((60, 120), "Architectural Impact for 2026 Teams", font=fonts["title"], fill=(255, 255, 255))
    draw.text((60, 190), "How GPT-6 Astra changes enterprise software architecture.", font=fonts["subtitle"], fill=(180, 240, 255))

    by = 265
    bh = 660
    draw.rounded_rectangle([60, by, W - 60, by + bh], radius=18, fill=(12, 55, 75), outline=accent_rgb, width=3)

    ty = by + 40
    draw.text((95, ty), "KEY ENTERPRISE TAKEAWAYS", font=fonts["heading"], fill=(0, 240, 255))

    points = [
        ("• Zero-Day Defense Pipelines", "Automated code auditing before merging PRs."),
        ("• End-to-End Task Execution", "Agents handle full Jira ticket to deployment loops."),
        ("• Multi-Modal Verification", "Visual GUI verification catches UI layout bugs."),
        ("• Strategic Model Routing", "Use Astra for complex OS tasks; 8B models for intent.")
    ]
    ty += 60
    for p_title, p_desc in points:
        draw.text((95, ty), p_title, font=fonts["heading"], fill=(255, 215, 100))
        ty += 38
        draw.text((95, ty), p_desc, font=fonts["body"], fill=(230, 245, 255))
        ty += 58

    return img

def render_astra_slide_5(bg_rgb=(4, 26, 36), accent_rgb=(0, 240, 255)):
    W, H = 1080, 1080
    img = Image.new("RGBA", (W, H), bg_rgb + (255,))
    draw = ImageDraw.Draw(img)
    fonts = get_fonts()

    draw_header_footer(draw, W, H, 5, 5, fonts, accent_rgb)

    draw.text((60, 120), "Stop Prompting. Start Architecting.", font=fonts["title"], fill=(255, 255, 255))
    draw.text((60, 190), "The future belongs to autonomous computer-use agents.", font=fonts["subtitle"], fill=(180, 240, 255))

    by = 265
    bh = 660
    draw.rounded_rectangle([60, by, W - 60, by + bh], radius=18, fill=(10, 45, 65), outline=(0, 255, 180), width=3)

    ty = by + 45
    draw.text((95, ty), "JOIN THE GPT-6 ASTRA DISCUSSION", font=fonts["heading"], fill=(0, 255, 180))

    ty += 65
    draw.text((95, ty), "Quick Question for CTOs, VPs of Eng & AI Leaders:", font=fonts["heading"], fill=(255, 255, 255))
    
    opts = [
        "1. Autonomous Zero-Day Vulnerability Patching",
        "2. Native OS Desktop Computer-Use Automation",
        "3. End-to-End Jira-to-Deployment Coding Loops"
    ]
    ty += 65
    for opt in opts:
        draw.text((95, ty), opt, font=fonts["heading"], fill=(255, 215, 100))
        ty += 60

    ty += 40
    draw.text((95, ty), "Drop your GPT-6 Astra setup thoughts below!", font=fonts["body"], fill=(230, 245, 255))

    return img

def create_astra_carousel_pdf(output_path="gpt6_astra_carousel.pdf"):
    slides = [
        render_astra_slide_1(),
        render_astra_slide_2(),
        render_astra_slide_3(),
        render_astra_slide_4(),
        render_astra_slide_5()
    ]
    images = [s.convert("RGB") for s in slides]
    images[0].save(output_path, "PDF", save_all=True, append_images=images[1:])
    print(f"[Success] Electric Cyber Cyan GPT-6 Astra PDF Carousel saved to {output_path}")
    return output_path

def main():
    draft_id = 1010
    title = "OpenAI Unveils GPT-6 Astra: Reaching Critical-Tier Cybersecurity & Computer Use"
    summary = "GPT-6 Astra becomes OpenAI's first model rated Critical in cybersecurity with native OS control."

    post_text = """OpenAI just unveiled GPT-6 Astra — its most capable frontier reasoning model to date.

It is the first model in OpenAI's history to reach the 'Critical' capability tier under its Preparedness Framework.

I don't think software engineering teams fully realize what this release signals for 2026.

Here is what makes GPT-6 Astra a fundamental shift in model architecture:

1. Critical Cybersecurity Capabilities  
Scans entire enterprise codebases for zero-day vulnerabilities and automatically generates unit-tested patches before exploit disclosure.

2. Native OS Computer Use  
Instead of relying on fragile DOM scrapers, Astra interacts directly with desktop GUIs, IDEs, and terminal consoles with human-level visual precision.

3. Autonomous End-to-End Execution  
Handles full engineering tickets — from reading bug reports in Jira to writing code, running local test suites, and opening verified GitHub PRs.

The room goes quiet when leaders inspect the benchmark results:

• 94.8% score on SWE-bench Verified  
• 94.2% automated security patch success rate  
• 80% reduction in manual operational task overhead  

The winning move in 2026 isn't treating AI as a chat widget.

It's building robust software architecture around autonomous computer-use models so they can execute safely in production.

Is your engineering team testing autonomous computer-use agents yet?

#GPT6 #OpenAI #AIArchitecture #SoftwareEngineering #TechLeadership #BuildInPublic #AI #CyberSecurity #MLOps"""

    booster_comment = """Quick question for CTOs, VPs of Engineering, and AI Leaders:

With GPT-6 Astra reaching Critical-tier cybersecurity and native computer use, which enterprise capability will your team deploy first?

1. Autonomous Zero-Day Vulnerability Patching
2. Native OS Desktop Computer-Use Automation
3. End-to-End Jira-to-Deployment Coding Loops

Drop your setup thoughts below! 👇"""

    output_dir = "generated_images"
    os.makedirs(output_dir, exist_ok=True)
    pdf_path = os.path.join(output_dir, "gpt6_astra_carousel.pdf")
    
    create_astra_carousel_pdf(pdf_path)

    brain_pdf = r"C:\Users\DELL\.gemini\antigravity\brain\4bfd1309-6272-48ea-a9ad-29f049789c81\gpt6_astra_carousel.pdf"
    shutil.copy(pdf_path, brain_pdf)

    desktop_pdf = r"C:\Users\DELL\OneDrive\Desktop\gpt6_astra_carousel.pdf"
    shutil.copy(pdf_path, desktop_pdf)

    res = make_api.post_to_make(
        post_text=post_text,
        image_path=pdf_path,
        draft_id=draft_id,
        is_manual=True,
        comment_text=booster_comment
    )
    print(f"Make.com Webhook Delivery Result: {res}")

if __name__ == "__main__":
    main()
