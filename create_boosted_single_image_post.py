"""
create_boosted_single_image_post.py
-----------------------------------
Generates and Delivers a Single Image Algorithm-Optimized LinkedIn Post in Solar Bronze Amber (#1C1004) Palette.
"""

import os
import shutil
import json
import db_utils
import make_api
import hero_statement_generator

def main():
    draft_id = 1011
    title = "Stop Overpaying for LLM Inference"
    summary = "Route 80% of tasks to fast 8B models, cut API bills by 72%."

    post_text = """Why 80% of enterprise AI projects overpay for LLM compute by routing every prompt to frontier models.

Most engineering teams chain raw LLM API calls together and send every user request to GPT-4o or Claude 3.5 Sonnet.

I don't think that is smart software architecture at all.

Here is what happens when an enterprise implements an Intent Gateway Model Router:

Simple intent classification and format parsing go to a fast 8B parameter model ($0.05 per M tokens).

Complex multi-step code synthesis and reasoning go to frontier models ($3.00 per M tokens).

The room goes quiet when leaders inspect the production benchmark results:

• Monthly LLM inference costs dropped by 72%  
• Average query latency fell from 2.4s to 0.8s  
• Unhandled schema exceptions dropped to 0.08%  

The winning move in 2026 isn't waiting for cheaper API pricing.

It's building deterministic software architecture around your models so they never burn cloud budget in production.

Is your engineering team routing all traffic to a single LLM, or have you built an intent gateway router?

#AIArchitecture #SystemDesign #SoftwareEngineering #TechLeadership #BuildInPublic #AI #Engineering #MLOps"""

    booster_comment = """Quick question for CTOs, VPs of Engineering, and AI Architects:

When optimizing enterprise LLM pipelines for speed and cost, which pattern yielded the highest ROI for your team?

1. Dynamic Intent Gateway Model Routing (8B + Frontier)
2. Hard Pydantic/JSON Schema Guardrail Validation
3. Deterministic State Machine Circuit Breakers

Drop your production setup below! 👇"""

    output_dir = "generated_images"
    os.makedirs(output_dir, exist_ok=True)

    # Render Single High-Impact Visual Graphic in Solar Bronze Amber (#1C1004) (Template 6)
    img_path = hero_statement_generator.generate_hero_statement_graphic(
        draft_id=draft_id,
        title=title,
        summary=summary,
        post_text=post_text,
        output_dir=output_dir,
        force_template="6"
    )

    brain_hero = r"C:\Users\DELL\.gemini\antigravity\brain\4bfd1309-6272-48ea-a9ad-29f049789c81\single_image_hero_amber.png"
    shutil.copy(img_path, brain_hero)

    desktop_hero = r"C:\Users\DELL\OneDrive\Desktop\single_image_hero_amber.png"
    shutil.copy(img_path, desktop_hero)

    # Deliver Single PNG Image Payload to Make.com Webhook
    res = make_api.post_to_make(
        post_text=post_text,
        image_path=img_path,
        draft_id=draft_id,
        is_manual=True,
        comment_text=booster_comment
    )
    print(f"Make.com Webhook Delivery Result: {res}")

if __name__ == "__main__":
    main()
