"""
post_claudefable_news_carousel.py
---------------------------------
Generates and Publishes Today's Breaking AI Model News Carousel:
"Claude Fable 5.1 Works Autonomously for 11 Days Straight to Prove Fermat's Last Theorem"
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

def draw_header_footer(draw, W, H, slide_num, total_slides, fonts, accent_rgb=(255, 77, 109)):
    # Header
    draw.text((60, 48), "ADVAITA CODE  |  BREAKING AI MODEL NEWS", font=fonts["small"], fill=(255, 190, 205))
    draw.text((W - 160, 48), f"SLIDE {slide_num}/{total_slides}", font=fonts["small"], fill=(220, 140, 160))
    draw.line([60, 85, W - 60, 85], fill=(100, 30, 45), width=1)

    # Footer
    draw.line([60, H - 70, W - 60, H - 70], fill=(100, 30, 45), width=1)
    draw.text((60, H - 48), "advaitacode.com", font=fonts["small"], fill=(220, 140, 160))
    if slide_num < total_slides:
        draw.text((W - 275, H - 48), "SWIPE FOR DETAILS ->", font=fonts["small"], fill=accent_rgb)
    else:
        draw.text((W - 285, H - 48), "JOIN DISCUSSION v", font=fonts["small"], fill=(255, 215, 100))

def render_news_slide_1(bg_rgb=(40, 8, 12), accent_rgb=(255, 77, 109)):
    W, H = 1080, 1080
    img = Image.new("RGBA", (W, H), bg_rgb + (255,))
    draw = ImageDraw.Draw(img)
    fonts = get_fonts()

    draw_header_footer(draw, W, H, 1, 5, fonts, accent_rgb)

    title = "Claude Fable 5.1 Runs 11 Days Autonomously"
    t_lines = hero_statement_generator.wrap_text_pixel_width(title, fonts["title"], 940)[:2]
    cy = 120
    for l in t_lines:
        draw.text((60, cy), l, font=fonts["title"], fill=(255, 255, 255))
        cy += 62

    draw.text((60, cy + 10), "Proving Fermat's Last Theorem without human intervention.", font=fonts["subtitle"], fill=(255, 190, 205))

    by = cy + 65
    bh = 580
    draw.rounded_rectangle([60, by, W - 60, by + bh], radius=18, fill=(65, 16, 25), outline=accent_rgb, width=3)

    ty = by + 40
    draw.text((95, ty), "THE LONG-HORIZON REASONING ERA", font=fonts["heading"], fill=(255, 120, 140))
    
    bullets = [
        "1. 264 hours of continuous unbroken self-directed execution.",
        "2. Computer-checked mathematical proof verified by Lean 4.",
        "3. Zero context loss over 40M+ cumulative reasoning steps.",
        "4. Shift: Moving from 10-second chat prompts to multi-week agentic execution."
    ]
    ty += 65
    for b in bullets:
        lines = hero_statement_generator.wrap_text_pixel_width(b, fonts["bullet"], 870)
        for l in lines:
            draw.text((95, ty), l, font=fonts["bullet"], fill=(255, 255, 255))
            ty += 42
        ty += 16

    draw.rounded_rectangle([95, ty + 10, W - 95, ty + 68], radius=12, fill=(25, 75, 65), outline=(0, 255, 180), width=2)
    draw.text((115, ty + 24), "MILESTONE: Longest autonomous AI execution loop in history.", font=fonts["small"], fill=(0, 255, 180))

    return img

def render_news_slide_2(bg_rgb=(40, 8, 12), accent_rgb=(255, 77, 109)):
    W, H = 1080, 1080
    img = Image.new("RGBA", (W, H), bg_rgb + (255,))
    draw = ImageDraw.Draw(img)
    fonts = get_fonts()

    draw_header_footer(draw, W, H, 2, 5, fonts, accent_rgb)

    draw.text((60, 120), "Breakthrough 1: Formal Verification", font=fonts["title"], fill=(255, 255, 255))
    draw.text((60, 190), "Mathematical code compilers eliminate hallucinated reasoning.", font=fonts["subtitle"], fill=(255, 190, 205))

    by = 260
    bh = 240
    draw.rounded_rectangle([60, by, W - 60, by + bh], radius=16, fill=(28, 6, 9), outline=accent_rgb, width=2)
    draw.rounded_rectangle([60, by, W - 60, by + 45], radius=16, fill=(75, 18, 28))
    draw.rectangle([60, by + 40, W - 60, by + 45], fill=(75, 18, 28))
    draw.text((90, by + 12), "lean4_prover.lean  |  AUTONOMOUS REASONING LOOP", font=fonts["small"], fill=(255, 190, 205))

    cy = by + 65
    draw.rectangle([68, cy, W - 68, cy + 45], fill=(80, 20, 35))
    draw.text((90, cy + 10), "- theorem fermat_last (a b c n : Nat) # 12% hallucination", font=fonts["mono"], fill=(255, 140, 160))

    cy += 58
    draw.rectangle([68, cy, W - 68, cy + 45], fill=(15, 65, 50))
    draw.text((90, cy + 10), "+ proof_state = Lean4.verify_kernel_proof(steps)", font=fonts["mono"], fill=(0, 255, 180))

    by = 540
    bh = 380
    draw.rounded_rectangle([60, by, W - 60, by + bh], radius=18, fill=(65, 16, 25), outline=(255, 77, 109), width=3)
    draw.text((95, by + 35), "FORMAL VERIFICATION BENCHMARK", font=fonts["heading"], fill=(255, 120, 150))
    
    draw.text((95, by + 90), "Reasoning Accuracy: 100% Deterministic", font=fonts["big_metric"], fill=(255, 255, 255))
    
    b_items = [
        "• Lean 4 kernel rejects invalid mathematical logic instantly.",
        "• Replaces fuzzy natural language self-critique with binary compilation.",
        "• Ensures zero logical drift across multi-day execution chains."
    ]
    by_t = by + 175
    for item in b_items:
        draw.text((95, by_t), item, font=fonts["body"], fill=(255, 230, 235))
        by_t += 42

    return img

def render_news_slide_3(bg_rgb=(40, 8, 12), accent_rgb=(255, 77, 109)):
    W, H = 1080, 1080
    img = Image.new("RGBA", (W, H), bg_rgb + (255,))
    draw = ImageDraw.Draw(img)
    fonts = get_fonts()

    draw_header_footer(draw, W, H, 3, 5, fonts, accent_rgb)

    draw.text((60, 120), "Breakthrough 2: State Checkpointing", font=fonts["title"], fill=(255, 255, 255))
    draw.text((60, 190), "Persistent tree-of-thought state snapshots survive API reboots.", font=fonts["subtitle"], fill=(255, 190, 205))

    cy = 265
    cw = 460
    ch = 300
    
    draw.rounded_rectangle([60, cy, 60 + cw, cy + ch], radius=16, fill=(75, 25, 45), outline=(255, 100, 140), width=3)
    draw.text((85, cy + 30), "Old Chat Loop", font=fonts["big_metric"], fill=(255, 120, 150))
    draw.text((85, cy + 105), "Single Context Window", font=fonts["heading"], fill=(255, 255, 255))
    draw.text((85, cy + 155), "Max 200k Tokens", font=fonts["mono"], fill=(255, 200, 210))
    draw.text((85, cy + 215), "Forgets after 30 Mins", font=fonts["subtitle"], fill=(240, 210, 220))

    cx2 = 60 + cw + 40
    draw.rounded_rectangle([cx2, cy, cx2 + cw, cy + ch], radius=16, fill=(20, 65, 55), outline=(0, 255, 180), width=3)
    draw.text((cx2 + 25, cy + 30), "Fable 5.1 Tree", font=fonts["big_metric"], fill=(0, 255, 180))
    draw.text((cx2 + 25, cy + 105), "State Checkpointing", font=fonts["heading"], fill=(255, 255, 255))
    draw.text((cx2 + 25, cy + 155), "Infinite Tree Memory", font=fonts["mono"], fill=(200, 255, 220))
    draw.text((cx2 + 25, cy + 215), "Runs 11+ Days Straight", font=fonts["subtitle"], fill=(200, 235, 225))

    by = 600
    bh = 330
    draw.rounded_rectangle([60, by, W - 60, by + bh], radius=18, fill=(65, 16, 25), outline=accent_rgb, width=3)
    draw.text((95, by + 35), "RESULT: UNBROKEN LONG-HORIZON EXECUTION", font=fonts["heading"], fill=(255, 180, 200))
    
    r_items = [
        "• Checkpoints proven lemmas to disk every 15 minutes.",
        "• Backtracks automatically when a mathematical branch dead-ends.",
        "• Enables continuous multi-day AI execution in enterprise software."
    ]
    ry = by + 95
    for item in r_items:
        draw.text((95, ry), item, font=fonts["body"], fill=(255, 235, 240))
        ry += 45

    return img

def render_news_slide_4(bg_rgb=(40, 8, 12), accent_rgb=(255, 77, 109)):
    W, H = 1080, 1080
    img = Image.new("RGBA", (W, H), bg_rgb + (255,))
    draw = ImageDraw.Draw(img)
    fonts = get_fonts()

    draw_header_footer(draw, W, H, 4, 5, fonts, accent_rgb)

    draw.text((60, 120), "What This Means for 2026 AI Teams", font=fonts["title"], fill=(255, 255, 255))
    draw.text((60, 190), "The paradigm shifts from quick responses to autonomous execution.", font=fonts["subtitle"], fill=(255, 190, 205))

    by = 265
    bh = 660
    draw.rounded_rectangle([60, by, W - 60, by + bh], radius=18, fill=(65, 16, 25), outline=accent_rgb, width=3)

    ty = by + 40
    draw.text((95, ty), "ENTERPRISE AI ARCHITECTURE SHIFTS", font=fonts["heading"], fill=(255, 180, 200))

    points = [
        ("• Automated Code Refactoring", "Agents can refactor 500k line codebases overnight."),
        ("• Formal Security Auditing", "Proves zero zero-day vulnerabilities via math."),
        ("• Asynchronous Operations", "Set a 7-day goal, inspect verified output next week."),
        ("• 100x Leverage for Engineers", "Architects guide goal trees; models write proofs.")
    ]
    ty += 60
    for p_title, p_desc in points:
        draw.text((95, ty), p_title, font=fonts["heading"], fill=(255, 215, 100))
        ty += 38
        draw.text((95, ty), p_desc, font=fonts["body"], fill=(255, 230, 235))
        ty += 58

    return img

def render_news_slide_5(bg_rgb=(40, 8, 12), accent_rgb=(255, 77, 109)):
    W, H = 1080, 1080
    img = Image.new("RGBA", (W, H), bg_rgb + (255,))
    draw = ImageDraw.Draw(img)
    fonts = get_fonts()

    draw_header_footer(draw, W, H, 5, 5, fonts, accent_rgb)

    draw.text((60, 120), "Stop Prompting. Start Architecting.", font=fonts["title"], fill=(255, 255, 255))
    draw.text((60, 190), "The future belongs to long-horizon autonomous agentic systems.", font=fonts["subtitle"], fill=(255, 190, 205))

    by = 265
    bh = 660
    draw.rounded_rectangle([60, by, W - 60, by + bh], radius=18, fill=(55, 12, 20), outline=(255, 77, 109), width=3)

    ty = by + 45
    draw.text((95, ty), "JOIN THE LONG-HORIZON DISCUSSION", font=fonts["heading"], fill=(255, 120, 150))

    ty += 65
    draw.text((95, ty), "Quick Question for CTOs, VPs of Eng & AI Researchers:", font=fonts["heading"], fill=(255, 255, 255))
    
    opts = [
        "1. Multi-Day Autonomous Codebase Refactoring",
        "2. Mathematical Formal Verification in Production",
        "3. Long-Horizon Tree Checkpointing Architecture"
    ]
    ty += 65
    for opt in opts:
        draw.text((95, ty), opt, font=fonts["heading"], fill=(255, 215, 100))
        ty += 60

    ty += 40
    draw.text((95, ty), "Drop your long-horizon agent setup in the comments below!", font=fonts["body"], fill=(255, 230, 235))

    return img

def create_news_carousel_pdf(output_path="claudefable_fermat_carousel.pdf"):
    slides = [
        render_news_slide_1(),
        render_news_slide_2(),
        render_news_slide_3(),
        render_news_slide_4(),
        render_news_slide_5()
    ]
    images = [s.convert("RGB") for s in slides]
    images[0].save(output_path, "PDF", save_all=True, append_images=images[1:])
    print(f"[Success] Breaking AI News PDF Carousel saved to {output_path}")
    return output_path

def main():
    draft_id = 1009
    title = "Claude Fable 5.1 Runs 11 Days Autonomously to Prove Fermat's Last Theorem"
    summary = "Breaking AI Model News: 264 hours of continuous unbroken self-directed execution."

    post_text = """Breaking AI Model News: Claude Fable 5.1 just ran autonomously for 11 days straight to produce a computer-checked formal proof of Fermat's Last Theorem.

264 hours of continuous, self-directed mathematical reasoning with zero human intervention.

I don't think people fully realize what this paradigm shift means for enterprise software engineering.

Here is what happens when an AI model moves from 10-second chat prompts to 11-day continuous execution loops:

1. Binary Formal Verification  
Instead of fuzzy natural language self-critique, the agent compiles every step against the Lean 4 proof checker. If the code doesn't compile, the branch dies.

2. Tree State Checkpointing  
The system saves persistent state snapshots every 15 minutes, allowing it to backtrack out of mathematical dead-ends without losing progress.

3. Asynchronous Long-Horizon Engineering  
Instead of asking an AI for quick snippets, architects set a high-level goal and inspect verified, bug-free output a week later.

The room goes quiet when computer scientists look at the production milestone:

• 264 hours of unbroken autonomous execution  
• 40,000,000+ cumulative reasoning steps  
• 100% verified mathematical proof by Lean 4  

The winning move in 2026 isn't writing longer system prompts.

It's building persistent long-horizon state architectures around models so they can work autonomously for days.

How is your engineering team preparing for multi-day autonomous AI agent execution?

#Claude #AIArchitecture #SoftwareEngineering #TechLeadership #BuildInPublic #AI #Engineering #Mathematics #ComputerScience"""

    booster_comment = """Quick question for CTOs, VPs of Engineering, and AI Researchers:

With long-horizon AI models running autonomously for days, which capability will transform your engineering workflow first?

1. Multi-Day Autonomous Codebase Refactoring
2. Mathematical Formal Verification in Production
3. Long-Horizon Tree Checkpointing Architecture

Drop your long-horizon agent setup below! 👇"""

    output_dir = "generated_images"
    os.makedirs(output_dir, exist_ok=True)
    pdf_path = os.path.join(output_dir, "claudefable_fermat_carousel.pdf")
    
    create_news_carousel_pdf(pdf_path)

    # Copy PDF to brain artifacts directory for user preview link
    brain_pdf = r"C:\Users\DELL\.gemini\antigravity\brain\4bfd1309-6272-48ea-a9ad-29f049789c81\claudefable_fermat_carousel.pdf"
    shutil.copy(pdf_path, brain_pdf)

    # Copy PDF to Desktop for immediate user access
    desktop_pdf = r"C:\Users\DELL\OneDrive\Desktop\claudefable_fermat_carousel.pdf"
    shutil.copy(pdf_path, desktop_pdf)

    # Render Single Hero PNG Image (Palette #18: Crimson Executive Maroon #28080C)
    img_path = hero_statement_generator.generate_hero_statement_graphic(
        draft_id=draft_id,
        title=title,
        summary=summary,
        post_text=post_text,
        output_dir=output_dir,
        force_template="18"
    )
    brain_hero = r"C:\Users\DELL\.gemini\antigravity\brain\4bfd1309-6272-48ea-a9ad-29f049789c81\claudefable_fermat_hero.png"
    shutil.copy(img_path, brain_hero)

    # Deliver PDF Carousel Payload to Make.com Webhook
    res = make_api.post_to_make(
        post_text=post_text,
        image_path=pdf_path,
        draft_id=draft_id,
        is_manual=True,
        comment_text=booster_comment
    )
    print(f"Make.com Webhook Delivery Result: {res}")

    if res:
        hist_file = "published_history.json"
        posted = set()
        if os.path.exists(hist_file):
            try:
                with open(hist_file, "r") as f:
                    posted = set(json.load(f))
            except Exception:
                pass
        posted.add(draft_id)
        with open(hist_file, "w") as f:
            json.dump(list(posted), f)
            
        db_utils.insert_published_post(340, post_text, "Published Breaking AI Model News Carousel (Claude Fable 5.1)")
        print(f"[Success]: Recorded Draft #{draft_id} in published history & PostgreSQL!")

if __name__ == "__main__":
    main()
