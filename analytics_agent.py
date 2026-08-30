"""
analytics_agent.py
-------------------
Tracks engagement metrics (likes, comments, shares, impressions) for published posts,
computes Reinforcement Learning (RL) Reward Scores, and provides RL feedback
for topic relevance and draft writing.

Formula:
    Reward Score (R) = (Likes * 1.0) + (Comments * 3.0) + (Shares * 5.0) + (Impressions * 0.05)

Usage:
    python analytics_agent.py --draft-id 87 --likes 45 --comments 12 --shares 5 --impressions 1200
    python analytics_agent.py --show-rankings
"""

import sys
import os
import json
import argparse

if sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

import db_utils


def record_metrics(draft_id: int, likes: int, comments: int, shares: int, impressions: int) -> float:
    """
    Saves engagement metrics for a post and returns the calculated Reward Score.
    """
    reward = db_utils.insert_or_update_analytics(
        draft_id=draft_id,
        likes=likes,
        comments=comments,
        shares=shares,
        impressions=impressions
    )
    print(f"Recorded metrics for Draft #{draft_id}:")
    print(f"   Likes: {likes} | Comments: {comments} | Shares: {shares} | Impressions: {impressions}")
    print(f"   RL Reward Score: {reward:.2f}")
    return reward


def get_rl_feedback_prompt() -> str:
    """
    Generates dynamic Reinforcement Learning feedback context to inject into LLM system prompts.
    """
    top_posts = db_utils.get_top_performing_posts(limit=3)
    if not top_posts:
        return ""
    
    examples_str = ""
    for i, post in enumerate(top_posts, 1):
        snippet = post["post_text"].replace("\n", " ")[:150]
        examples_str += f"\n- Example #{i} [Reward: {post['reward_score']:.1f} | Pillar: {post.get('content_pillar', 'N/A')}]: \"{snippet}...\""

    return f"""

REINFORCEMENT LEARNING (RL) PERFORMANCE FEEDBACK:
Our audience responds best to posts with high engagement scores. 
Below are our top 3 highest-performing historical posts (Highest Reward Scores):
{examples_str}

Instruction: Emulate the hook structure, depth of insight, and tone of these top-performing posts while writing.
"""


def show_analytics_summary():
    """
    Prints a summary of top-performing posts and RL pillar weights.
    """
    separator = "=" * 70
    print(f"\n{separator}")
    print("  ADVAITA LINKEDIN AGENT — REINFORCEMENT LEARNING ANALYTICS")
    print(separator)
    
    top_posts = db_utils.get_top_performing_posts(limit=5)
    if not top_posts:
        print("  No post analytics recorded yet.")
        print(f"{separator}\n")
        return
        
    print("\n  TOP PERFORMING POSTS (BY RL REWARD SCORE):")
    for i, post in enumerate(top_posts, 1):
        print(f"\n  #{i} Draft #{post['draft_id']} | Reward Score: {post['reward_score']:.2f}")
        print(f"     Title: {post['title']}")
        print(f"     Metrics: {post['likes']} Likes | {post['comments']} Comments | {post['shares']} Shares | {post['impressions']} Impressions")
        if post.get('content_pillar'):
            print(f"     Pillar: {post['content_pillar']} | Angle: {post.get('angle', 'N/A')}")

    pillar_weights = db_utils.get_pillar_performance_weights()
    if pillar_weights:
        print("\n  CONTENT PILLAR PERFORMANCE WEIGHTS:")
        for pillar, avg_r in sorted(pillar_weights.items(), key=lambda x: x[1], reverse=True):
            print(f"     - {pillar:.<25} Avg Reward: {avg_r:.2f}")

    print(f"\n{separator}\n")


def main():
    parser = argparse.ArgumentParser(description="LinkedIn Post Analytics & Reinforcement Learning Agent")
    parser.add_argument("--draft-id", type=int, help="Draft ID to update analytics for.")
    parser.add_argument("--likes", type=int, default=0, help="Number of likes.")
    parser.add_argument("--comments", type=int, default=0, help="Number of comments.")
    parser.add_argument("--shares", type=int, default=0, help="Number of shares.")
    parser.add_argument("--impressions", type=int, default=0, help="Number of impressions.")
    parser.add_argument("--show-rankings", action="store_true", help="Display top performing posts and RL weights.")

    args = parser.parse_args()

    # Ensure DB tables exist
    db_utils.init_db()

    if args.draft_id is not None:
        record_metrics(args.draft_id, args.likes, args.comments, args.shares, args.impressions)
    elif args.show_rankings:
        show_analytics_summary()
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
