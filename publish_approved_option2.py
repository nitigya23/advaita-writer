"""
publish_approved_option2.py
---------------------------
Publishes the user-approved Option 2 (Espresso Progress Bar Graphic + New Engineering Hashtags)
directly to LinkedIn via Make.com API and records it in PostgreSQL.
"""

import os
import db_utils
import make_api

def main():
    draft_id = 104
    img_path = "generated_images/draft_104.png"
    
    post_text = """We keep telling AI agents to "check their own work."

And we're watching them hallucinate faster.

Here's what we found when audits revealed compounding errors in our LLM pipelines:

• Self-correction loops degrade output quality by ~11% per iteration
• Each loop adds 800ms–2s of latency
• Costs balloon before anyone notices the drift

Why?

Because an LLM "correcting" itself is just a confident system generating new tokens over flawed ones. It's not debugging.

It's GIGO with extra steps.

The fix wasn't more clever prompting.

It was deterministic schema validation — hard-stopping the output against a fixed contract before it ever loops back.

Accuracy went up.
Latency plummeted.
Costs dropped 30%.

The lesson:

Give agents autonomy before you give them boundaries, and you're building a feedback loop for failure.

We removed "self-reflection" from the critical path entirely. Now it's an offline, human-reviewed step — not a runtime crutch.

Are you running error-correction loops in production?
What guardrails are you using that actually work?

#SoftwareEngineering #SystemDesign #MLOps #BuildInPublic #AIArchitecture"""

    print("Publishing approved Option 2 (Espresso Progress Bar Graphic) to LinkedIn...")
    res = make_api.post_to_make(post_text, img_path, draft_id=draft_id, is_manual=True)
    print(f"Make.com Response: {res}")
    
    if res:
        db_utils.insert_published_post(draft_id, post_text, "Posted on user explicit approval of Option 2 Espresso Graphic")
        print("Successfully recorded post in PostgreSQL published_posts!")

if __name__ == "__main__":
    main()
