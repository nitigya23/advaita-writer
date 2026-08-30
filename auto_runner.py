"""
auto_runner.py
--------------
Automated 3x Daily Publishing Daemon for Advaita LinkedIn Agent.
Target Schedule: STRICTLY 9:00 AM, 1:00 PM (13:00), and 7:00 PM (19:00) IST DAILY.
"""

import os
import sys
import time
import subprocess
from datetime import datetime

if sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

import db_utils

TARGET_HOURS = [9, 13, 19]  # 9:00 AM, 1:00 PM, 7:00 PM IST
last_fired_hour_date = None

print("======================================================")
print(" ADVAITA LINKEDIN AGENT — 3x DAILY AUTOMATED DAEMON")
print(" Target Schedule: STRICTLY 9:00 AM, 1:00 PM, and 7:00 PM IST")
print(" Visual Format  : 14-Color Bright High-Contrast Visual Cards")
print(" Organic Boost  : First-Comment Velocity Catalyst Active")
print("======================================================")

while True:
    now = datetime.now()
    today_hour_key = f"{now.strftime('%Y-%m-%d')}_{now.hour}"
    
    # Fire strictly when current hour matches 9 AM, 1 PM, or 7 PM
    if now.hour in TARGET_HOURS and last_fired_hour_date != today_hour_key:
        print(f"\n[{now.strftime('%Y-%m-%d %H:%M:%S')}] Schedule trigger active for {today_hour_key}. Executing 3x daily pipeline...")
        last_fired_hour_date = today_hour_key
        
        try:
            result = subprocess.run(
                [sys.executable, "run_3x_daily_cron.py"],
                check=True,
                text=True,
                capture_output=True
            )
            print(result.stdout)
        except subprocess.CalledProcessError as e:
            print(f"[Daemon Error] Scheduled pipeline execution failed: {e.stderr}", file=sys.stderr)
            
    # Check every 60 seconds
    time.sleep(60)
