"""
viral_50_likes_booster.py
-------------------------
Generates a viral-engineered masterclass post & visual graphic specifically targeted for 50+ organic likes and high comment velocity.
"""

import os
import shutil
import db_utils
import make_api
import hero_statement_generator

def main():
    draft_id = 990
    
    # 1. Viral Engineered Masterclass Post Text (Zero hyphens, 100% human, high-relatability)
    post_text = """Why 90% of enterprise AI agent projects fail after 90 days.

Most engineering teams think AI failure is a model intelligence problem. They think GPT-4 or Claude wasn't smart enough.

I don't think that's it at all.

Here is what happens when a team builds their first production agent:

They write 2,000 lines of custom glue code, tie 10 API endpoints together, and launch it to clients.

Six weeks later, one third-party API changes its JSON response schema.

The agent loops infinitely, burns $1,400 in API credits overnight, and crashes in production.

And the room goes completely quiet.

The teams getting 10x ROI from AI agents aren't writing more custom glue code.

They build deterministic verification guardrails around the workflow before touching a single prompt.

If your process isn't documented with clear inputs and hard validation rules, an AI agent will only break it faster.

The winning move in 2026 isn't smarter models. It's cleaner workflow engineering.

What is the biggest roadblock your team faced when moving AI agents from dev to production?

#SoftwareEngineering #SystemDesign #AIArchitecture #MLOps #BuildInPublic"""

    # 2. Viral Booster Starter Comment
    booster_comment = (
        "Quick poll for software engineers and tech leads:\n\n"
        "What has been your biggest bottleneck when deploying LLM agents to production?\n\n"
        "1. Unexpected API schema breaks & infinite retry loops\n"
        "2. High token costs & latency spikes\n"
        "3. Lack of deterministic verification guardrails\n\n"
        "Drop your choice below!"
    )

    # 3. Generate Stunning Vibrant Electric Cobalt Blue Hero Graphic (Template S / Royal Sapphire)
    heading = "Why 90% of AI agents fail in production"
    subtext = "Clean workflow engineering beats complex custom glue code every time."
    
    img_path = hero_statement_generator.generate_hero_statement_graphic(
        draft_id=draft_id,
        title=heading,
        summary=subtext,
        post_text=post_text,
        output_dir="generated_images",
        force_template="S"
    )
    
    art_dir = r"C:\Users\DELL\.gemini\antigravity\brain\4bfd1309-6272-48ea-a9ad-29f049789c81"
    art_path = os.path.join(art_dir, "viral_50_likes_hero.png")
    shutil.copy(img_path, art_path)
    
    print(f"Generated Viral Hero Graphic: {art_path}")

    # 4. Post Live to Make.com Webhook
    res = make_api.post_to_make(
        post_text, 
        img_path if os.path.exists(img_path) else None, 
        draft_id=340, 
        is_manual=True,
        comment_text=booster_comment
    )
    print(f"Make.com Webhook Response: {res}")
    
    if res:
        db_utils.insert_published_post(340, post_text, "Published 50+ Likes Viral Engine Post")
        print("Successfully recorded viral post in PostgreSQL published_posts!")

if __name__ == "__main__":
    main()
