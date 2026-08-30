"""
discovery_agent.py
------------------
Collects daily AI/tech content for Advaita's content pipeline from
RSS feeds and web scraping.

Sources:
  - OpenAI Blog (RSS)
  - Anthropic Blog (RSS)
  - TechCrunch AI (RSS)
  - GitHub Trending (HTML via BeautifulSoup)

Usage:
    python discovery_agent.py [--run-tests]

Requirements:
    pip install requests feedparser beautifulsoup4
"""

import os
import sys
import json

if sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')
import argparse
import textwrap
from datetime import datetime, timedelta, timezone
import time
from typing import TypedDict, List
import difflib
import re

import requests
import feedparser
from bs4 import BeautifulSoup

import db_utils


# ---------------------------------------------------------------------------
# Types & Constants
# ---------------------------------------------------------------------------

class FeedItem(TypedDict):
    title: str
    summary: str
    source: str
    url: str
    published_date: str

# Look back window: 48 hours
TIME_WINDOW = timedelta(hours=48)
SIMILARITY_THRESHOLD = 0.85

SOURCES = {
    "OpenAI": "https://openai.com/blog/rss.xml",
    "Anthropic": "https://tim-hilde.github.io/anthropic-rss/rss.xml",
    "TechCrunch AI": "https://techcrunch.com/category/artificial-intelligence/feed/",
    "GitHub Trending": "https://github.com/trending",
    "Reddit AI": "https://www.reddit.com/r/artificial/top/.rss?t=day",
    "Quora AI": "https://www.quora.com/topic/Artificial-Intelligence/rss"
}


# ---------------------------------------------------------------------------
# Utility Functions
# ---------------------------------------------------------------------------

def clean_html(raw_html: str) -> str:
    """Removes HTML tags and returns plain text."""
    soup = BeautifulSoup(raw_html, "html.parser")
    return soup.get_text(separator=" ", strip=True)


def extract_sentences(text: str, num_sentences: int = 2) -> str:
    """Crude extraction of first N sentences."""
    # Split on period followed by space, or end of string.
    sentences = [s.strip() for s in re.split(r'\.\s+|\.$', text) if s.strip()]
    if not sentences:
        return text.strip()
    
    selected = sentences[:num_sentences]
    return ". ".join(selected) + "."


def is_similar(text1: str, text2: str) -> bool:
    """Checks if two strings are highly similar (for deduplication)."""
    return difflib.SequenceMatcher(None, text1.lower(), text2.lower()).ratio() > SIMILARITY_THRESHOLD


# ---------------------------------------------------------------------------
# Data Collection Functions
# ---------------------------------------------------------------------------

def fetch_rss_feed(source_name: str, feed_url: str) -> List[FeedItem]:
    """Fetches and parses an RSS feed."""
    items: List[FeedItem] = []
    
    # We use requests first because feedparser can sometimes be blocked by User-Agent checks
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Advaita-Discovery/1.0'}
    
    try:
        response = requests.get(feed_url, headers=headers, timeout=15)
        response.raise_for_status()
    except Exception as e:
        print(f"  ⚠️  Warning: Failed to fetch {source_name}: {e}", file=sys.stderr)
        return items

    feed = feedparser.parse(response.content)
    
    now = datetime.now(timezone.utc)

    for entry in feed.entries:
        # Parse date
        pub_date = now # default if missing
        if hasattr(entry, 'published_parsed') and entry.published_parsed:
            pub_date = datetime.fromtimestamp(time.mktime(entry.published_parsed), timezone.utc)
        elif hasattr(entry, 'updated_parsed') and entry.updated_parsed:
            pub_date = datetime.fromtimestamp(time.mktime(entry.updated_parsed), timezone.utc)
            
        # Filter by date window (48 hours)
        if now - pub_date > TIME_WINDOW:
            continue

        title = clean_html(entry.get('title', 'No Title'))
        
        # Some feeds use 'summary', some use 'description' or 'content'
        raw_summary = entry.get('summary', '')
        if not raw_summary and hasattr(entry, 'content'):
            raw_summary = entry.content[0].value
            
        cleaned_summary = clean_html(raw_summary)
        short_summary = extract_sentences(cleaned_summary, 2)
        
        if not short_summary:
            short_summary = "No summary provided."

        items.append(FeedItem(
            title=title,
            summary=short_summary,
            source=source_name,
            url=entry.get('link', ''),
            published_date=pub_date.strftime("%Y-%m-%dT%H:%M:%SZ")
        ))
        
    return items


def fetch_github_trending() -> List[FeedItem]:
    """Scrapes GitHub trending repositories for today."""
    items: List[FeedItem] = []
    source_name = "GitHub Trending"
    url = SOURCES[source_name]
    
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Advaita-Discovery/1.0'}
    
    try:
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
    except Exception as e:
        print(f"  ⚠️  Warning: Failed to fetch {source_name}: {e}", file=sys.stderr)
        return items
        
    soup = BeautifulSoup(response.text, "html.parser")
    
    # GitHub trending repos are inside <article class="Box-row">
    articles = soup.find_all("article", class_="Box-row")
    
    now_str = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    
    for article in articles:
        h2 = article.find("h2", class_="h3 lh-condensed")
        if not h2:
            continue
            
        a_tag = h2.find("a")
        repo_path = a_tag.get("href", "").strip("/")
        repo_url = f"https://github.com/{repo_path}"
        
        # repo_path usually looks like "owner / repo" in text, let's clean it up
        title = "".join(a_tag.stripped_strings).replace("\n", "").replace(" ", "")
        title = f"Trending Repo: {title}"
        
        p_tag = article.find("p", class_="col-9 color-fg-muted my-1 pr-4")
        summary = p_tag.get_text(strip=True) if p_tag else "No description provided."
        
        items.append(FeedItem(
            title=title,
            summary=summary,
            source=source_name,
            url=repo_url,
            published_date=now_str
        ))
        
    return items


def collect_all_data() -> tuple[List[FeedItem], dict[str, int], List[str]]:
    """
    Runs all collectors.
    Returns: (all_items, stats_by_source, failed_sources)
    """
    all_items = []
    stats = {src: 0 for src in SOURCES}
    failed = []
    
    for source_name, source_url in SOURCES.items():
        if source_name == "GitHub Trending":
            items = fetch_github_trending()
        else:
            items = fetch_rss_feed(source_name, source_url)
            
        if not items:
            # Could mean no items in last 48 hours, or could mean failure. 
            # We assume failure if it returns exactly 0 to be cautious in our summary, 
            # though it might just be quiet. For simplicity, we just say 0 items found.
            # (Note: real failures log a warning internally and return [])
            failed.append(source_name)
        else:
            if source_name in failed:
                failed.remove(source_name)  # if we logged a fail but somehow got items?
                
        stats[source_name] = len(items)
        all_items.extend(items)
        
    return all_items, stats, failed


def get_existing_db_titles() -> List[str]:
    """Fetches all existing topic titles from PostgreSQL to prevent processing duplicate news items across days."""
    try:
        conn = db_utils.get_connection()
        with conn.cursor() as cur:
            cur.execute("SELECT title FROM topics;")
            rows = cur.fetchall()
            return [row[0] for row in rows if row[0]]
    except Exception:
        return []
    finally:
        if 'conn' in locals() and conn:
            conn.close()


def deduplicate_items(items: List[FeedItem]) -> tuple[List[FeedItem], int]:
    """
    Removes items with highly similar titles within the batch AND against existing PostgreSQL topics.
    Returns: (unique_items, num_duplicates_removed)
    """
    existing_db_titles = get_existing_db_titles()
    unique_items: List[FeedItem] = []
    duplicates_removed = 0
    
    for item in items:
        # Check against already saved DB topics
        is_dup = any(is_similar(item["title"], db_title) for db_title in existing_db_titles)
        
        # Check against current batch unique items
        if not is_dup:
            for existing in unique_items:
                if is_similar(item["title"], existing["title"]):
                    is_dup = True
                    break
        
        if is_dup:
            duplicates_removed += 1
        else:
            unique_items.append(item)
            
    return unique_items, duplicates_removed


# ---------------------------------------------------------------------------
# Database & CLI & Execution
# ---------------------------------------------------------------------------

def save_to_json(items: List[FeedItem]) -> str:
    """Saves items to data/daily_feed_YYYY-MM-DD.json"""
    os.makedirs("data", exist_ok=True)
    
    today_str = datetime.now().strftime("%Y-%m-%d")
    filename = f"data/daily_feed_{today_str}.json"
    
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(items, f, indent=2, ensure_ascii=False)
        
    return filename


def test_db_write():
    """Inserts 1 test item and confirms it is retrievable."""
    print("\n  [Test] Verifying PostgreSQL writes...", file=sys.stderr)
    try:
        now = datetime.now(timezone.utc)
        tid = db_utils.insert_topic("Test DB Topic", "Test DB Summary", "Test Suite", "http://test", now)
        
        # Verify it's retrievable
        conn = db_utils.get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT title FROM topics WHERE topic_id = %s", (tid,))
                res = cur.fetchone()
                if res and res[0] == "Test DB Topic":
                    print(f"  ✅ [Test] DB insert and retrieve successful (topic_id={tid}).", file=sys.stderr)
                else:
                    print("  ❌ [Test] DB retrieve failed (row not found).", file=sys.stderr)
        finally:
            conn.close()
    except Exception as e:
        print(f"  ❌ [Test] DB test failed: {e}", file=sys.stderr)


def run_collection(is_test: bool = False) -> List[FeedItem]:
    separator = "=" * 72
    print(f"\n{separator}")
    print("  ADVAITA DISCOVERY AGENT")
    print(f"  Looking back {TIME_WINDOW.days} days")
    print(separator)
    
    print("\n  Fetching from sources...", file=sys.stderr)
    
    if is_test:
        test_db_write()
        
    raw_items, stats, failed = collect_all_data()
    
    print("  Deduplicating items...", file=sys.stderr)
    unique_items, dupes_removed = deduplicate_items(raw_items)
    
    db_writes = 0
    if unique_items:
        print("  Writing to PostgreSQL database...", file=sys.stderr)
        for item in unique_items:
            try:
                pub_date = datetime.strptime(item["published_date"], "%Y-%m-%dT%H:%M:%SZ")
                topic_id = db_utils.insert_topic(
                    title=item["title"],
                    summary=item["summary"],
                    source=item["source"],
                    url=item["url"],
                    published_date=pub_date
                )
                item["topic_id"] = topic_id
                db_writes += 1
            except Exception as e:
                print(f"  ⚠️  Warning: DB insert failed for '{item['title'][:30]}...': {e}", file=sys.stderr)
    
    print(f"\n{separator}")
    print("  COLLECTION SUMMARY")
    print(separator)
    
    for src, count in stats.items():
        if src in failed:
            print(f"  ❌ {src:.<25} Failed or 0 recent items")
        else:
            print(f"  ✅ {src:.<25} {count} items")
            
    print(f"\n  Total collected (raw) : {len(raw_items)}")
    print(f"  Duplicates removed    : {dupes_removed}")
    print(f"  Final unique items    : {len(unique_items)}")
    print(f"  Written to Database   : {db_writes}")
    
    if unique_items:
        filepath = save_to_json(unique_items)
        print(f"\n  💾 Saved successfully to: {filepath}")
    else:
        print("\n  ⚠️  No items collected. Nothing was saved.")
        
    print(f"{separator}\n")
    return unique_items


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="discovery_agent.py",
        description=(
            "Collects daily AI/tech content for Advaita's content pipeline.\n"
            "Fetches from RSS feeds and scrapes GitHub trending, then outputs JSON."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=textwrap.dedent("""\
            Setup:
              pip install requests feedparser beautifulsoup4

            Examples:
              # Run daily collection and save to data/ folder
              python discovery_agent.py
              
              # Run tests (does the same thing, verbose output)
              python discovery_agent.py --run-tests
        """),
    )
    
    parser.add_argument("--run-tests", action="store_true", help="Run a live test collection.")
    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()
    
    # Both test and normal run do the same core collection, 
    # but we use the flag for explicitness
    run_collection(is_test=args.run_tests)


if __name__ == "__main__":
    main()
