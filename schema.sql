-- schema.sql
-- PostgreSQL Schema for Advaita Content Pipeline

-- 1. Topics (News items discovered)
CREATE TABLE topics (
    topic_id SERIAL PRIMARY KEY,
    title TEXT NOT NULL,
    summary TEXT,
    source TEXT,
    url TEXT,
    published_date TIMESTAMP,
    collected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. Relevance Scores (Output from relevance_agent)
CREATE TABLE relevance_scores (
    score_id SERIAL PRIMARY KEY,
    topic_id INTEGER REFERENCES topics(topic_id) ON DELETE CASCADE,
    ai_relevance NUMERIC(5,2),
    business_relevance NUMERIC(5,2),
    viral_potential NUMERIC(5,2),
    audience_fit NUMERIC(5,2),
    final_score NUMERIC(5,2),
    reasoning TEXT,
    scored_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 3. Content Strategy (Output from content_strategy_agent)
CREATE TABLE content_strategy (
    strategy_id SERIAL PRIMARY KEY,
    topic_id INTEGER REFERENCES topics(topic_id) ON DELETE CASCADE,
    content_pillar TEXT,
    angle TEXT,
    suggested_tone TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 4. Brand Memory (Core Advaita identity context)
CREATE TABLE brand_memory (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 5. Drafts (Output from writer_agent)
CREATE TABLE drafts (
    draft_id SERIAL PRIMARY KEY,
    topic_id INTEGER REFERENCES topics(topic_id) ON DELETE CASCADE,
    version INTEGER DEFAULT 1,
    post_text TEXT NOT NULL,
    status TEXT DEFAULT 'draft',
    parent_draft_id INTEGER REFERENCES drafts(draft_id) ON DELETE SET NULL,
    generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 6. Brand Checks (Output from brand_alignment_agent)
CREATE TABLE brand_checks (
    check_id SERIAL PRIMARY KEY,
    draft_id INTEGER REFERENCES drafts(draft_id) ON DELETE CASCADE,
    verdict TEXT,
    reasoning TEXT,
    checked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 7. Approvals (Human or final pipeline review)
CREATE TABLE approvals (
    approval_id SERIAL PRIMARY KEY,
    draft_id INTEGER REFERENCES drafts(draft_id) ON DELETE CASCADE,
    status TEXT,
    reason TEXT,
    approved_by TEXT,
    approved_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 8. Published Posts (Final pushed content)
CREATE TABLE published_posts (
    published_id SERIAL PRIMARY KEY,
    draft_id INTEGER REFERENCES drafts(draft_id) ON DELETE CASCADE,
    final_content TEXT NOT NULL,
    channel TEXT DEFAULT 'linkedin',
    linkedin_url TEXT,
    posted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 9. Analytics (Performance metrics for published posts)
CREATE TABLE analytics (
    analytics_id SERIAL PRIMARY KEY,
    published_id INTEGER REFERENCES published_posts(published_id) ON DELETE CASCADE,
    impressions INTEGER DEFAULT 0,
    likes INTEGER DEFAULT 0,
    comments INTEGER DEFAULT 0,
    shares INTEGER DEFAULT 0,
    dms INTEGER DEFAULT 0,
    recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Seed Brand Memory
INSERT INTO brand_memory (key, value) VALUES 
('positioning', 'AI + Automation + Applied Innovation'),
('tone', 'Analytical, direct, occasionally provocative when the argument calls for it'),
('target_icp', 'SMEs needing automation, educational institutions, recruitment/hiring sector'),
('writing_style', 'Hook -> Insight -> Why it matters -> Advaita perspective -> CTA'),
('cta_style', 'End with a genuine, specific question to the reader, not generic engagement bait');
