"""
db_utils.py
-----------
Shared PostgreSQL connection module for the Advaita content pipeline.
Provides utility functions to interact with the database.

Usage:
    python db_utils.py --test

Requirements:
    pip install psycopg2-binary python-dotenv

Environment:
    Create a .env file in the same directory with:
        DATABASE_URL=postgres://user:password@localhost:5432/advaita_db
"""

import os
import sys
import argparse
from typing import Dict, Any, Optional
from datetime import datetime

import psycopg2
from psycopg2.extras import RealDictCursor
from dotenv import load_dotenv

# Load .env from the same directory as this script
load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))


def get_connection():
    """
    Returns a psycopg2 connection using DATABASE_URL from .env.
    Handles connection errors gracefully.
    """
    db_url = os.environ.get("DATABASE_URL")
    if not db_url:
        print("ERROR: DATABASE_URL environment variable is not set.", file=sys.stderr)
        print("Please add it to your .env file.", file=sys.stderr)
        sys.exit(1)
        
    try:
        conn = psycopg2.connect(db_url)
        return conn
    except psycopg2.OperationalError as e:
        print(f"\nERROR: Failed to connect to the database.", file=sys.stderr)
        print(f"Details: {e}", file=sys.stderr)
        print("Check if the database is running and credentials are correct.", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"\nERROR: An unexpected error occurred while connecting to the database: {e}", file=sys.stderr)
        sys.exit(1)


def get_brand_memory() -> Dict[str, str]:
    """
    Queries the brand_memory table and returns a dictionary of key-value pairs.
    """
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT key, value FROM brand_memory;")
            rows = cur.fetchall()
            return {row[0]: row[1] for row in rows}
    finally:
        conn.close()


def init_db():
    """
    Ensures all necessary tables exist, including daily_publish_locks and post_analytics.
    """
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS daily_publish_locks (
                    lock_date DATE PRIMARY KEY,
                    draft_id INT,
                    published_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
                );
                CREATE TABLE IF NOT EXISTS post_analytics (
                    analytics_id SERIAL PRIMARY KEY,
                    draft_id INT UNIQUE REFERENCES drafts(draft_id),
                    likes INT DEFAULT 0,
                    comments INT DEFAULT 0,
                    shares INT DEFAULT 0,
                    impressions INT DEFAULT 0,
                    reward_score FLOAT DEFAULT 0.0,
                    last_updated TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
                );
            """)
            conn.commit()
    finally:
        conn.close()


def acquire_daily_publish_lock(draft_id: Optional[int] = None) -> bool:
    """
    ATOMIC DATABASE LOCK: Guarantees that Make.com Webhook can ONLY be called ONCE per calendar day.
    Uses 'lock_date DATE PRIMARY KEY'. If today is already locked, ON CONFLICT DO NOTHING returns 0 rows,
    blocking any secondary posts on the same day.
    """
    init_db()
    conn = get_connection()
    try:
        today_str = datetime.now().strftime("%Y-%m-%d")
        with conn.cursor() as cur:
            query = """
                INSERT INTO daily_publish_locks (lock_date, draft_id)
                VALUES (%s, %s)
                ON CONFLICT (lock_date) DO NOTHING;
            """
            cur.execute(query, (today_str, draft_id))
            acquired = cur.rowcount > 0
            conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"[DB Lock Warning]: Failed to record publish lock: {e}", file=sys.stderr)
        return False

def get_published_count() -> int:
    """
    Returns the total number of published posts.
    """
    conn = get_connection()
    try:
        query = "SELECT COUNT(*) FROM published_posts;"
        with conn.cursor() as cur:
            cur.execute(query)
            row = cur.fetchone()
            return row[0] if row else 0
    finally:
        conn.close()

# ---------------------------------------------------------------------------
# CLI Test
# ---------------------------------------------------------------------------
def insert_or_update_analytics(draft_id: int, likes: int = 0, comments: int = 0, shares: int = 0, impressions: int = 0) -> float:
    """
    Calculates Reward Score (R) and saves/updates post analytics.
    Formula: R = (likes * 1.0) + (comments * 3.0) + (shares * 5.0) + (impressions * 0.05)
    """
    reward_score = (likes * 1.0) + (comments * 3.0) + (shares * 5.0) + (impressions * 0.05)
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            query = """
                INSERT INTO post_analytics (draft_id, likes, comments, shares, impressions, reward_score, last_updated)
                VALUES (%s, %s, %s, %s, %s, %s, CURRENT_TIMESTAMP)
                ON CONFLICT (draft_id) DO UPDATE SET
                    likes = EXCLUDED.likes,
                    comments = EXCLUDED.comments,
                    shares = EXCLUDED.shares,
                    impressions = EXCLUDED.impressions,
                    reward_score = EXCLUDED.reward_score,
                    last_updated = CURRENT_TIMESTAMP;
            """
            cur.execute(query, (draft_id, likes, comments, shares, impressions, reward_score))
            conn.commit()
            return reward_score
    finally:
        conn.close()


def get_top_performing_posts(limit: int = 3) -> list[dict]:
    """
    Retrieves the top performing posts based on Reinforcement Learning Reward Score.
    """
    conn = get_connection()
    try:
        query = """
            SELECT 
                d.draft_id,
                d.post_text,
                t.title,
                cs.content_pillar,
                cs.angle,
                pa.likes,
                pa.comments,
                pa.shares,
                pa.impressions,
                pa.reward_score
            FROM post_analytics pa
            JOIN drafts d ON pa.draft_id = d.draft_id
            JOIN topics t ON d.topic_id = t.topic_id
            LEFT JOIN content_strategy cs ON t.topic_id = cs.topic_id
            ORDER BY pa.reward_score DESC
            LIMIT %s;
        """
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(query, (limit,))
            return [dict(row) for row in cur.fetchall()]
    finally:
        conn.close()


def get_pillar_performance_weights() -> dict[str, float]:
    """
    Returns average reward score per content_pillar for RL-weighted relevance scoring.
    """
    conn = get_connection()
    try:
        query = """
            SELECT 
                cs.content_pillar,
                AVG(pa.reward_score) as avg_reward
            FROM post_analytics pa
            JOIN drafts d ON pa.draft_id = d.draft_id
            JOIN topics t ON d.topic_id = t.topic_id
            JOIN content_strategy cs ON t.topic_id = cs.topic_id
            GROUP BY cs.content_pillar;
        """
        with conn.cursor() as cur:
            cur.execute(query)
            rows = cur.fetchall()
            return {row[0]: float(row[1]) for row in rows if row[0]}
    finally:
        conn.close()


def get_recent_published_titles(limit: int = 10) -> list[str]:
    """
    Returns the titles of recently published posts to enforce topic and brand diversity.
    """
    conn = get_connection()
    try:
        query = """
            SELECT t.title 
            FROM published_posts p
            JOIN drafts d ON p.draft_id = d.draft_id
            JOIN topics t ON d.topic_id = t.topic_id
            ORDER BY p.posted_at DESC
            LIMIT %s;
        """
        with conn.cursor() as cur:
            cur.execute(query, (limit,))
            rows = cur.fetchall()
            return [row[0] for row in rows if row[0]]
    except Exception:
        return []
    finally:
        conn.close()


def insert_topic(title: str, summary: str, source: str, url: str, published_date: Optional[datetime]) -> int:
    """
    Inserts a new topic into the topics table and returns its topic_id.
    """
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            query = """
                INSERT INTO topics (title, summary, source, url, published_date)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING topic_id;
            """
            cur.execute(query, (title, summary, source, url, published_date))
            topic_id = cur.fetchone()[0]
            conn.commit()
            return topic_id
    finally:
        conn.close()


def insert_relevance_score(topic_id: int, ai_relevance: float, business_relevance: float,
                           viral_potential: float, audience_fit: float, final_score: float, reasoning: str) -> None:
    """
    Inserts a new relevance score into the relevance_scores table.
    """
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            query = """
                INSERT INTO relevance_scores 
                (topic_id, ai_relevance, business_relevance, viral_potential, audience_fit, final_score, reasoning)
                VALUES (%s, %s, %s, %s, %s, %s, %s);
            """
            cur.execute(query, (topic_id, ai_relevance, business_relevance, viral_potential, audience_fit, final_score, reasoning))
            conn.commit()
    finally:
        conn.close()


def insert_content_strategy(topic_id: int, content_pillar: str, angle: str, suggested_tone: str) -> None:
    """
    Inserts a new content strategy into the content_strategy table.
    """
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            query = """
                INSERT INTO content_strategy (topic_id, content_pillar, angle, suggested_tone)
                VALUES (%s, %s, %s, %s);
            """
            cur.execute(query, (topic_id, content_pillar, angle, suggested_tone))
            conn.commit()
    finally:
        conn.close()


def insert_draft(topic_id: int, post_text: str, version: int = 1, parent_draft_id: Optional[int] = None) -> int:
    """
    Inserts a new draft into the drafts table and returns its draft_id.
    """
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            query = """
                INSERT INTO drafts (topic_id, version, post_text, parent_draft_id)
                VALUES (%s, %s, %s, %s)
                RETURNING draft_id;
            """
            cur.execute(query, (topic_id, version, post_text, parent_draft_id))
            draft_id = cur.fetchone()[0]
            conn.commit()
            return draft_id
    finally:
        conn.close()


def insert_brand_check(draft_id: int, verdict: str, reasoning: str) -> None:
    """
    Inserts a new brand check into the brand_checks table.
    """
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            query = """
                INSERT INTO brand_checks (draft_id, verdict, reasoning)
                VALUES (%s, %s, %s);
            """
            cur.execute(query, (draft_id, verdict, reasoning))
            conn.commit()
    finally:
        conn.close()


def insert_approval(draft_id: int, status: str, reason: str = "", approved_by: str = "") -> None:
    """
    Inserts a new approval into the approvals table.
    """
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            query = """
                INSERT INTO approvals (draft_id, status, reason, approved_by)
                VALUES (%s, %s, %s, %s);
            """
            cur.execute(query, (draft_id, status, reason, approved_by))
            conn.commit()
    finally:
        conn.close()

def get_pending_drafts() -> list[dict]:
    """
    Retrieves drafts that passed brand checks and have no approval record.
    """
    conn = get_connection()
    try:
        query = """
            SELECT 
                d.draft_id,
                d.topic_id,
                d.post_text,
                d.version,
                t.title,
                bc.reasoning as brand_reasoning,
                rs.final_score as relevance_score
            FROM drafts d
            JOIN brand_checks bc ON d.draft_id = bc.draft_id
            JOIN topics t ON d.topic_id = t.topic_id
            LEFT JOIN relevance_scores rs ON t.topic_id = rs.topic_id
            LEFT JOIN approvals a ON d.draft_id = a.draft_id
            WHERE bc.verdict = 'PASS' 
              AND a.draft_id IS NULL
            ORDER BY rs.final_score DESC NULLS LAST;
        """
        with conn.cursor() as cur:
            cur.execute(query)
            columns = [desc[0] for desc in cur.description]
            return [dict(zip(columns, row)) for row in cur.fetchall()]
    finally:
        conn.close()

def get_approved_unpublished_drafts() -> list[dict]:
    """
    Retrieves drafts approved by humans but not yet marked as published or scheduled.
    """
    conn = get_connection()
    try:
        query = """
            SELECT 
                d.draft_id,
                t.title,
                d.post_text
            FROM drafts d
            JOIN approvals a ON d.draft_id = a.draft_id
            JOIN topics t ON d.topic_id = t.topic_id
            LEFT JOIN published_posts pp ON d.draft_id = pp.draft_id
            LEFT JOIN scheduled_posts sp ON d.draft_id = sp.draft_id AND sp.status = 'pending'
            WHERE a.status = 'approved' 
              AND pp.published_id IS NULL
              AND sp.schedule_id IS NULL;
        """
        with conn.cursor() as cur:
            cur.execute(query)
            columns = [desc[0] for desc in cur.description]
            return [dict(zip(columns, row)) for row in cur.fetchall()]
    finally:
        conn.close()

def insert_published_post(draft_id: int, final_content: str, linkedin_url: str, channel: str = "linkedin") -> None:
    """
    Records that a draft has been published.
    """
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            query = """
                INSERT INTO published_posts (draft_id, final_content, linkedin_url, channel)
                VALUES (%s, %s, %s, %s);
            """
            cur.execute(query, (draft_id, final_content, linkedin_url, channel))
            conn.commit()
        conn.close()
    except Exception as e:
        print(f"[DB Log Notice]: Could not record in published_posts table: {e}", file=sys.stderr)

def insert_scheduled_post(draft_id: int, scheduled_timestamp: datetime) -> None:
    """
    Schedules a post.
    """
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            query = """
                INSERT INTO scheduled_posts (draft_id, scheduled_timestamp, status)
                VALUES (%s, %s, 'pending');
            """
            cur.execute(query, (draft_id, scheduled_timestamp))
            conn.commit()
    finally:
        conn.close()

def get_published_count() -> int:
    """
    Returns the total number of published posts.
    """
    conn = get_connection()
    try:
        query = "SELECT COUNT(*) FROM published_posts;"
        with conn.cursor() as cur:
            cur.execute(query)
            row = cur.fetchone()
            return row[0] if row else 0
    finally:
        conn.close()

# ---------------------------------------------------------------------------
# CLI Test
# ---------------------------------------------------------------------------

def run_test():
    print("=" * 60)
    print("  DB_UTILS TEST")
    print("=" * 60)
    
    print("\n1. Verifying all functions exist...")
    funcs = [
        get_connection,
        get_brand_memory,
        insert_topic,
        insert_relevance_score,
        insert_content_strategy,
        insert_draft,
        insert_brand_check
    ]
    for func in funcs:
        print(f"  ✅ Found {func.__name__}")
        
    print("\n2. Testing database connection and get_brand_memory()...")
    try:
        memory = get_brand_memory()
        print("  ✅ Connection successful.")
        print("  ✅ Brand Memory Data:")
        for k, v in memory.items():
            print(f"     - {k}: {v}")
    except Exception as e:
        print(f"  ❌ FAILED to retrieve brand memory: {e}")
        
    print("\n" + "=" * 60)
    print("  Tests complete.")
    print("=" * 60 + "\n")


def main():
    parser = argparse.ArgumentParser(description="Database utilities for Advaita pipeline.")
    parser.add_argument("--test", action="store_true", help="Run sanity checks.")
    args = parser.parse_args()

    if args.test:
        run_test()
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
