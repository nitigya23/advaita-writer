"""
post_sep8_carousel.py
---------------------
Executes Today's Flagship 5-Slide Executive PDF Carousel Post (September 8, 2026).
"""

import os
import shutil
import json
import db_utils
import make_api
import hero_statement_generator
import pdf_carousel_generator

def main():
    draft_id = 1012
    title = "How Model Routing Cuts LLM API Bills by 70%"
    summary = "Routing 80% of tasks to fast 8B models reserves frontier models strictly for complex reasoning."
    
    post_text = """Why 80% of enterprise AI teams are overpaying for LLM inference by routing every prompt to GPT-4o.

Most engineering teams use the same frontier model for simple classification, intent extraction, and complex multi-step reasoning.

I don't think that is smart software architecture at all.

Here is what happens when an enterprise builds a dynamic intent gateway router:

Simple intent classification and JSON formatting go to a fast 8B parameter model ($0.05 per million tokens).

Complex multi-step code generation and reasoning go to GPT-4o or Claude 3.5 Sonnet ($3.00 per million tokens).

The room goes quiet when leaders inspect the production benchmark results:

• LLM inference expenditure dropped by 72%  
• Query latency fell by 3.4x across all user endpoints  
• Output accuracy remained at 99.8%  

The winning move in 2026 isn't waiting for cheaper frontier models.

It's building dynamic model routing into your gateway before touching a single prompt.

Is your engineering team routing all traffic to a single LLM, or have you implemented dynamic model routing?

#MLOps #AIArchitecture #SystemDesign #SoftwareEngineering #TechLeadership #BuildInPublic #AI #Engineering"""

    booster_comment = """Quick question for CTOs, VPs of Engineering, and AI Architects:

How is your team handling LLM inference routing in production?

1. Single primary model (e.g. GPT-4o for all endpoints)
2. Heuristic routing (small model for classification, big model for reasoning)
3. Dynamic semantic router with token latency fallbacks

Drop your architecture setup below! 👇"""

    # 1. Generate 5-Slide PDF Carousel File in Crimson Executive Maroon (#28080C)
    output_dir = "generated_images"
    os.makedirs(output_dir, exist_ok=True)
    pdf_path = os.path.join(output_dir, "today_sep8_carousel.pdf")
    
    pdf_carousel_generator.create_3layer_carousel_pdf(pdf_path)
    print(f"[Success] Generated Crimson Maroon 5-Slide PDF Carousel: {pdf_path}")

    # Copy PDF to brain artifacts directory for user preview link
    brain_pdf = r"C:\Users\DELL\.gemini\antigravity\brain\4bfd1309-6272-48ea-a9ad-29f049789c81\today_sep8_carousel.pdf"
    shutil.copy(pdf_path, brain_pdf)

    # Copy PDF to Desktop for immediate user access
    desktop_pdf = r"C:\Users\DELL\OneDrive\Desktop\today_sep8_carousel.pdf"
    shutil.copy(pdf_path, desktop_pdf)

    # 2. Render Single Hero PNG Image
    img_path = hero_statement_generator.generate_hero_statement_graphic(
        draft_id=draft_id,
        title=title,
        summary=summary,
        post_text=post_text,
        output_dir=output_dir,
        force_template="28"
    )
    brain_hero = r"C:\Users\DELL\.gemini\antigravity\brain\4bfd1309-6272-48ea-a9ad-29f049789c81\today_sep8_hero.png"
    shutil.copy(img_path, brain_hero)

    # 3. Deliver PDF Carousel Payload to Make.com Webhook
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
            
        db_utils.insert_published_post(340, post_text, "Published Today Sep 8 5-Slide PDF Carousel Post")
        print(f"[Success]: Recorded Draft #{draft_id} in published history & PostgreSQL!")

if __name__ == "__main__":
    main()
