"""
post_maroon_carousel_live.py
----------------------------
Executes Live Publication of 5-Slide Executive PDF Carousel in Crimson Executive Maroon (#28080C).
"""

import os
import shutil
import json
import db_utils
import make_api
import hero_statement_generator
import pdf_carousel_generator

def main():
    draft_id = 1008
    title = "The 3-Layer Agent Architecture Masterclass"
    summary = "How top 1% engineering teams achieve 99.94% uptime in production."
    
    post_text = """Why 90% of enterprise AI agent deployments crash when scaling beyond 1,000 active users.

Most software engineering teams build AI agents by chaining raw LLM API calls together with custom prompt instructions.

I don't think that is the right architecture at all.

Here is what happens when an upstream database schema updates or an external API endpoint throttles:

The raw LLM enters an unconstrained retry loop, inflates token latency by 8x, and burns thousands in cloud compute before quiet-failing in production.

Then top 1% AI engineering teams adopted the 3-Layer Agent Architecture Pattern:

Layer 1: Hard Pydantic Schema Validation  
Guarantees every input and output structure matches strict binary schemas before reaching business logic.

Layer 2: Dynamic Intent Model Gateway Router  
Routes 80% of routine classification tasks to fast 8B models, reserving frontier models strictly for complex multi-step reasoning.

Layer 3: Self-Healing Circuit Breaker State Machine  
Intercepts schema drift, isolated exceptions, and rate limits with deterministic recovery states instead of infinite LLM loops.

The room goes quiet when leaders inspect the production benchmark results:

• System uptime increased from 91.2% to 99.94%  
• Unhandled schema exceptions dropped to near zero  
• Monthly LLM inference costs decreased by 3.6x  

The winning move in 2026 isn't writing cleverer system prompts.

It's building deterministic software architecture around your models so they never have room to fail in production.

Is your engineering team relying on raw prompt loops, or have you implemented the 3-Layer Agent Pattern?

#AIArchitecture #SystemDesign #SoftwareEngineering #TechLeadership #BuildInPublic #AI #Engineering #MachineLearning #MLOps #SoftwareArchitecture"""

    booster_comment = """Quick question for CTOs, VPs of Engineering, and Lead Architects:

When scaling LLM agents in enterprise environments, which of these 3 layers had the biggest impact on your system stability?

1. Hard Pydantic/JSON Schema validation guardrails
2. Dynamic intent model routing gateways
3. Deterministic circuit breaker state machines

Drop your architecture setup below! 👇"""

    # 1. Generate 5-Slide PDF Carousel File in Crimson Executive Maroon (#28080C)
    output_dir = "generated_images"
    os.makedirs(output_dir, exist_ok=True)
    pdf_path = os.path.join(output_dir, "3layer_agent_maroon_carousel.pdf")
    
    pdf_carousel_generator.create_3layer_carousel_pdf(pdf_path)
    print(f"[Success] Generated Crimson Maroon 5-Slide PDF Carousel: {pdf_path}")

    # Copy PDF to brain artifacts directory for user preview link
    brain_pdf = r"C:\Users\DELL\.gemini\antigravity\brain\4bfd1309-6272-48ea-a9ad-29f049789c81\3layer_agent_maroon_carousel.pdf"
    shutil.copy(pdf_path, brain_pdf)

    # Copy PDF to Desktop for immediate user access
    desktop_pdf = r"C:\Users\DELL\OneDrive\Desktop\3layer_agent_maroon_carousel.pdf"
    shutil.copy(pdf_path, desktop_pdf)

    # 2. Deliver PDF Carousel Payload to Make.com Webhook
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
            
        db_utils.insert_published_post(340, post_text, "Published 5-Slide PDF Carousel in Crimson Executive Maroon")
        print(f"[Success]: Recorded Draft #{draft_id} in published history & PostgreSQL!")

if __name__ == "__main__":
    main()
