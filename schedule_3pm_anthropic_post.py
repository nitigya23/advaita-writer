"""
schedule_3pm_anthropic_post.py
------------------------------
Schedules and posts the Anthropic/Claude Masterclass Post + Velvet Purple Diff View Graphic + Booster Comment
at 3:00 PM today (2026-08-24 15:00:00 local time).
"""

import os
import time
import datetime
import db_utils
import make_api

def main():
    target_time = datetime.datetime(2026, 8, 24, 15, 0, 0)
    now = datetime.datetime.now()
    
    print("========================================================")
    print(" 3:00 PM ANTHROPIC POST SCHEDULER (HUMAN VOICE & ZERO HYPHENS)")
    print(f" Current Local Time: {now.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f" Target Schedule Time: {target_time.strftime('%Y-%m-%d %H:%M:%S')}")
    print("========================================================\n")
    
    draft_id = 346
    img_path = "generated_images/draft_346.png"
    
    post_text = """Anthropic just moved Claude's Computer Use and Model Context Protocol to General Availability.

Most people read this as a minor feature update. They think it just means Claude can click desktop buttons now.

I don't think that's it at all.

Here is what happens when engineering leads build custom API wrappers for every internal tool:

Six months down the line, half those connectors break every time an endpoint schema updates.

Then Anthropic did something radical.

They gave Claude a mouse and browser tree access, and handed the open protocol standard over to the Linux Foundation.

The room goes quiet when leaders realize what this actually means.

You don't need a custom API integration for every legacy internal tool anymore.

If a human employee can log in and click a button, an agentic protocol can execute it.

The custom API glue code era is over. Standardized protocol execution is replacing bespoke integration pipelines.

The companies winning with AI aren't writing more API wrappers.

They are standardizing their internal workflows so agentic protocols can execute them out of the box.

Is your team still writing custom API wrappers, or are you building for protocol driven agent execution?

#Anthropic #Claude35 #AgenticAI #SystemDesign #BuildInPublic"""

    booster_comment = (
        "Quick question for the community:\n\n"
        "If you've already started exploring MCP or Anthropic's Computer Use, "
        "what's been the biggest bottleneck, enterprise security, permissioning, or execution latency?\n\n"
        "Drop your experience below!"
    )

    seconds_to_wait = (target_time - now).total_seconds()
    if seconds_to_wait > 0:
        print(f"Waiting {int(seconds_to_wait)} seconds until 3:00 PM (15:00:00)...")
        time.sleep(seconds_to_wait)
        
    print(f"\n[3:00 PM Reached!] Publishing Anthropic Masterclass Post #{draft_id} to LinkedIn...")
    res = make_api.post_to_make(
        post_text, 
        img_path if os.path.exists(img_path) else None, 
        draft_id=draft_id, 
        is_manual=True,
        comment_text=booster_comment
    )
    print(f"Make.com Response: {res}")
    
    if res:
        db_utils.insert_published_post(340, post_text, "Posted 3:00 PM Anthropic Claude scheduled post with Velvet Purple Graphic and Booster Comment")
        print("Successfully recorded 3:00 PM post in PostgreSQL published_posts!")

if __name__ == "__main__":
    main()
