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
    Retrieves drafts approved by humans but not yet marked as published.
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
            WHERE a.status = 'approved' 
              AND pp.published_id IS NULL;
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
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            query = """
                INSERT INTO published_posts (draft_id, final_content, linkedin_url, channel)
                VALUES (%s, %s, %s, %s);
            """
            cur.execute(query, (draft_id, final_content, linkedin_url, channel))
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
