"""
virality_engine.py
------------------
Advanced Content Analytics & Predictive Virality Engine.
Analyzes post text structure, hook strength, readability index, and historical pillar performance
to calculate dynamic, realistic impression forecasts and virality scores.
"""

import re
import sys

if sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

import db_utils


def analyze_hook_strength(first_line: str) -> float:
    """
    Evaluates hook power based on length, pattern-interrupt words, numbers, and questions.
    """
    if not first_line:
        return 50.0
    
    score = 60.0
    words = first_line.split()
    
    # Ideal hook length: 5 to 14 words
    if 5 <= len(words) <= 14:
        score += 15.0
    elif len(words) > 20:
        score -= 10.0
        
    # Check for numbers or statistics
    if re.search(r'\d+', first_line):
        score += 10.0
        
    # Check for strong power words / contrast
    power_words = ["stop", "never", "why", "how", "secret", "truth", "future", "built", "replaces", "dead", "shift", "unreal"]
    if any(pw in first_line.lower() for pw in power_words):
        score += 15.0
        
    # Check for question mark
    if "?" in first_line:
        score += 5.0

    return min(98.0, max(40.0, score))


def analyze_readability(post_text: str) -> float:
    """
    Evaluates post skimmability, whitespace distribution, bullet points, and word count.
    """
    if not post_text:
        return 50.0
    
    lines = [l.strip() for l in post_text.splitlines() if l.strip()]
    words = post_text.split()
    word_count = len(words)
    
    score = 65.0
    
    # Ideal LinkedIn post length: 80 to 140 words
    if 80 <= word_count <= 140:
        score += 15.0
    elif word_count > 200:
        score -= 15.0
        
    # Bullet points boost skimmability
    bullet_count = len(re.findall(r'^[•\-\⚡\*]', post_text, re.MULTILINE))
    if bullet_count >= 2:
        score += 15.0
        
    # Short paragraphs (generous whitespace)
    avg_line_words = word_count / max(1, len(lines))
    if avg_line_words <= 18:
        score += 10.0

    return min(96.0, max(35.0, score))


def predict_virality(post_text: str, relevance_score, pillar: str = "") -> dict:
    """
    Generates a dynamic, content-aware performance prediction based on deep text analysis
    and historical RL pillar weights.
    """
    try:
        relevance_score = float(relevance_score) if relevance_score is not None else 50.0
    except (ValueError, TypeError):
        relevance_score = 50.0
    lines = [l.strip() for l in post_text.splitlines() if l.strip()]
    first_line = lines[0] if lines else ""
    
    hook_score = analyze_hook_strength(first_line)
    readability_score = analyze_readability(post_text)
    
    # Fetch historical pillar multiplier from DB
    pillar_multiplier = 1.0
    try:
        pillar_weights = db_utils.get_pillar_performance_weights()
        if pillar and pillar in pillar_weights:
            avg_r = float(pillar_weights[pillar])
            pillar_multiplier = max(0.8, min(1.3, avg_r / 300.0))
    except Exception:
        pillar_multiplier = 1.0

    # Composite Virality Score (0 - 100)
    virality_score = (
        (relevance_score * 0.35) +
        (hook_score * 0.35) +
        (readability_score * 0.30)
    ) * pillar_multiplier

    virality_score = round(min(98.0, max(32.0, virality_score)), 1)
    
    # Calculate realistic impression range
    base_impressions = int(virality_score * 28.5)
    min_impressions = int(base_impressions * 0.75)
    max_impressions = int(base_impressions * 1.35)
    
    # Virality status tier
    if virality_score >= 82:
        status_tag = "HIGH VIRALITY POTENTIAL"
        tier_color = "#10B981" # Green
    elif virality_score >= 65:
        status_tag = "SOLID ENGAGEMENT"
        tier_color = "#3B82F6" # Blue
    else:
        status_tag = "MODERATE REACH"
        tier_color = "#F59E0B" # Amber

    return {
        "virality_score": f"{virality_score}%",
        "raw_virality": virality_score,
        "est_impressions": f"{min_impressions:,} - {max_impressions:,}",
        "hook_score": f"{hook_score:.0f}/100",
        "readability_score": f"{readability_score:.0f}/100",
        "virality_tag": status_tag,
        "tier_color": tier_color
    }
