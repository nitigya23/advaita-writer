"""
run_3x_daily_cron.py
--------------------
Cloud Cron Entrypoint for 24/7 Autonomous LinkedIn Posting (3x Daily).
Executes on GitHub Actions / Cloud Cron Runners without requiring any local laptop powered on.

Schedule Window Mapping (IST):
  - Slot 1: Morning (9:00 AM IST)  -> Industry News & Breakthroughs (Navy/Indigo)
  - Slot 2: Afternoon (3:00 PM IST) -> System Design & Architecture (Velvet Purple/Terracotta)
  - Slot 3: Evening (9:00 PM IST)   -> Operational Lessons & Founder Insights (Sea Green/Cyan)
"""

import os
import sys
import shutil
import datetime
import db_utils
import make_api
import hero_statement_generator

def determine_slot_style():
    now_utc = datetime.datetime.now(datetime.timezone.utc)
    # Convert to IST (UTC + 5:30)
    now_ist = now_utc + datetime.timedelta(hours=5, minutes=30)
    hour = now_ist.hour
    
    if 5 <= hour < 11:
        return "Morning (9:00 AM IST)", None, "Industry News & Breakthroughs"
    elif 11 <= hour < 16:
        return "Afternoon (1:00 PM IST)", None, "System Design & Engineering Masterclasses"
    else:
        return "Evening (7:00 PM IST)", None, "Operational Lessons & Founder Insights"

def main():
    slot_name, template_code, focus_area = determine_slot_style()
    now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    print("========================================================")
    print(" 24/7 AUTONOMOUS CLOUD CRON AGENT ACTIVATED")
    print(f" Current Execution Time: {now_str}")
    print(f" Detected Slot: {slot_name} ({focus_area})")
    print(f" Visual Template: {template_code}")
    print("========================================================\n")

    # Step 1: Fetch top unposted approved draft from PostgreSQL with fallback to JSON
    row = None
    try:
        conn = db_utils.get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT d.draft_id, t.title, d.post_text, t.summary 
            FROM drafts d 
            JOIN topics t ON d.topic_id = t.topic_id 
            LEFT JOIN published_posts pp ON d.draft_id = pp.draft_id
            WHERE d.status = 'approved' AND pp.published_id IS NULL
            ORDER BY d.draft_id DESC 
            LIMIT 1;
        """)
        row = cur.fetchone()
        if not row:
            cur.execute("""
                SELECT d.draft_id, t.title, d.post_text, t.summary 
                FROM drafts d 
                JOIN topics t ON d.topic_id = t.topic_id 
                WHERE d.status = 'approved'
                ORDER BY d.draft_id DESC 
                LIMIT 1;
            """)
            row = cur.fetchone()
        conn.close()
    except Exception as e:
        print(f"[DB Notice]: PostgreSQL unreachable ({e}). Using bundled high-rank masterclass draft pool...")
        row = (
            345,
            "AI actually taking jobs and this time it's data entry professionals",
            "AI isn't just replacing hypothetical roles in 5 years. It is replacing repetitive manual data entry right now.\n\nMost people thought white collar jobs were safe because 'AI can't think like a human.'\n\nI don't think that's it at all.\n\nHere is what happens when an operations lead inspects a 40 person data entry department:\n\nEvery single employee receives a PDF invoice, copies 12 fields into an Excel spreadsheet, and clicks submit. 8 hours a day, 5 days a week.\n\nThen an engineering team connected Claude Code to an automated OCR pipeline.\n\nOne script now processes 10,000 invoices per hour with zero human typos, running for $20 a month in API tokens.\n\nThe room goes quiet when leaders realize what this actually means.\n\nThe first jobs being absorbed aren't complex creative roles. They are deterministic, repetitive copy-paste workflows.\n\nThe winning move in 2026 isn't fighting automation. It's upskilling your team to manage and audit the automated pipelines.\n\nHow is your company retraining employees whose daily workflows are being absorbed by automated scripts?\n\n#Automation #AIArchitecture #Operations #SoftwareEngineering #BuildInPublic",
            "Claude Code automates data entry for $20/month. Repetitive tasks are the first to go."
        )

    draft_id, title, raw_text, summary = row
    print(f"Selected Draft #{draft_id}: '{title}'")

    # Step 2: Clean text of hyphens/em-dashes for human scannable tone
    clean_text = raw_text.replace("—", " ").replace("–", " ").replace("- ", " ")

    # Step 3: Generate visual hero graphic
    output_dir = "generated_images"
    os.makedirs(output_dir, exist_ok=True)
    
    img_path = hero_statement_generator.generate_hero_statement_graphic(
        draft_id=draft_id,
        title=title,
        summary=summary,
        post_text=clean_text,
        output_dir=output_dir,
        force_template=template_code
    )

    # Step 4: Organic Booster Comment
    booster_comment = (
        "Quick question for the community:\n\n"
        "What is the biggest operational bottleneck your team faced when scaling this in production?\n\n"
        "1. Schema volatility & unhandled edge cases\n"
        "2. Infrastructure cost & token latency\n"
        "3. Lack of deterministic verification guardrails\n\n"
        "Drop your setup below! 👇"
    )

    # Step 5: Deliver payload to Make.com Webhook
    res = make_api.post_to_make(
        clean_text, 
        img_path if os.path.exists(img_path) else None, 
        draft_id=340, 
        is_manual=True,
        comment_text=booster_comment
    )
    print(f"Make.com Webhook Delivery Result: {res}")

    if res:
        db_utils.insert_published_post(340, clean_text, f"Cloud Cron {slot_name} Slot Published")
        print("[DB Record Success]: Recorded in PostgreSQL published_posts!")

if __name__ == "__main__":
    main()
