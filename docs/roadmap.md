# AdvaitaCode Future Technical Roadmap & Architecture

This document provides a 6-phase engineering and strategic roadmap to transform **AdvaitaCode** into India's premier practical placement-preparation platform. It addresses all technical, algorithmic, and architectural limitations identified in [`docs/biases.md`](file:///c:/Users/Manoj/Documents/GitHub/LinkedIn%20Agent/docs/biases.md).

---

## 1. Brand Positioning & Target Content Mix

### Core Brand Identity
AdvaitaCode rejects generic tech news aggregation. Every single post must explicitly answer the central question for computer science students and job aspirants: **"Will this post help me get placed?"**

### Target Content Distribution Matrix
```mermaid
pie title AdvaitaCode Content Mix
    "Placement Preparation" : 40
    "Coding Challenges & DSA" : 25
    "AI Tools & Student Productivity" : 15
    "Tech News Explained (Career Angle)" : 10
    "Community & Engagement" : 10
```

* **40% Placement Preparation:** Company hiring trends, interview questions, recruiter insights, resume roasts, placement roadmaps.
* **25% Coding Challenges & DSA:** Daily coding challenges, 60-second DSA breakdowns, SQL Saturday, 30-Day Placement Challenge.
* **15% AI Tools & Student Productivity:** Practical student workflows (Claude, Cursor, NotebookLM, Gemini CLI).
* **10% Tech News Explained:** Filtered tech news interpreted strictly through a career/interview lens with an **AdvaitaCode Insight**.
* **10% Community Content:** Weekly polls, success stories, resume reviews, student achievements.

---

## 2. The 20 Specialized Content Formats

1. **Daily Coding Challenge (#DayX):** Array/String/Graph problem with test cases and $O(n)$ complexity challenge.
2. **Interview Question of the Day:** Real company tags (e.g., Amazon Q: `HashMap` vs `ConcurrentHashMap` vs `Hashtable`).
3. **Placement Tips:** Actionable advice (e.g., 3 mistakes that get freshers rejected).
4. **DSA in 60 Seconds:** Visual breakdown of algorithm, time complexity, and practical applications (e.g., Kadane's algorithm).
5. **Latest Tech News Explained:** Breaking news re-interpreted: *"Why should a student care?"*
6. **Company Hiring Trends:** Skill requirements and interview patterns for Google, Microsoft, Amazon, TCS, Infosys, Accenture.
7. **Resume Roast:** Weekly community resume teardowns every Friday.
8. **Weekly MCQ Quiz:** Multiple-choice technical questions with answers revealed the next day.
9. **SQL Saturday:** Weekly SQL query problem (e.g., find second highest salary).
10. **System Design Sunday:** Architectural diagrams (Load Balancers, Redis, Kafka, Microservices, JWT, REST APIs).
11. **30-Day Placement Challenge:** Structured 30-day preparation series from Day 1 to Mock Interview.
12. **AI Tool of the Week:** Student workflows using NotebookLM, Claude, Gemini CLI, Cursor.
13. **GitHub Project Showcase:** Weekly beginner project blueprints (Expense Tracker, Weather App, AI Chatbot).
14. **Interview Experience:** Real student interview rounds, questions, and preparation strategies.
15. **Placement Statistics:** Hiring market trends and in-demand skills report.
16. **Mini Notes:** Visual cheat-sheets (e.g., Process vs Thread vs Coroutine).
17. **Weekly Poll:** High-engagement polls on languages, tech stacks, and career preferences.
18. **Recruiter Perspective:** Insights from hiring managers on resume screening and candidate evaluation.
19. **LinkedIn Profile Review:** Step-by-step optimization guides for student profiles.
20. **Placement Roadmaps:** Shareable reference roadmaps (90 Days to Crack TCS, 60 Days to Learn Java, 45 Days SQL).

---

## 3. Weekly Content Calendar Matrix

| Day | Morning Slot (08:30 AM) | Evening Slot (06:30 PM) | Signature Hashtag |
| :--- | :--- | :--- | :--- |
| **Monday** | Daily Coding Challenge | Placement Tip | `#AdvaitaCodeDailyChallenge` |
| **Tuesday** | Interview Question of the Day | AI Tool of the Week | `#InterviewQuestionOfTheDay` |
| **Wednesday** | Tech News Explained | Resume Tip / Review | `#AIForStudents` |
| **Thursday** | DBMS / Core Computer Science | Mock Interview Question | `#OneConceptOneMinute` |
| **Friday** | GitHub Project Showcase | Success Story / Resume Roast | `#ResumeReviewFriday` |
| **Saturday** | Aptitude & MCQ Quiz | SQL Saturday Challenge | `#SQLSaturday` |
| **Sunday** | System Design Sunday | Weekly Recap & Poll | `#SystemDesignSunday` |

---

## 4. 6-Phase Technical Architecture Roadmap

```mermaid
flowchart TD
    P1[Phase 1: Dual-Engine Data Ingestion] --> P2[Phase 2: LLM Provider Abstraction]
    P2 --> P3[Phase 3: Multi-Template Writer Engine]
    P3 --> P4[Phase 4: Semantic Deduplication & Evaluator]
    P4 --> P5[Phase 5: Multi-Media & Visual Renderer]
    P5 --> P6[Phase 6: Direct LinkedIn API & Feedback Loop]
```

### Phase 1: Dual-Engine Data Ingestion Infrastructure
* **News & Hiring Scrapers:** Upgrade [`discovery_agent.py`](file:///c:/Users/Manoj/Documents/GitHub/LinkedIn%20Agent/discovery_agent.py) to fetch company career news (TCS, Infosys, Google, Microsoft), hiring statistics, and tech updates.
* **Evergreen Problem Bank (`data/evergreen_bank/`):**
  * `dsa_problems.json`: Problem statements, test cases, constraints, $O(n)$ complexity hints.
  * `sql_problems.json`: Schema definitions, sample rows, target queries.
  * `quizzes.json`: MCQ questions, options A–D, detailed solution notes.
  * `system_design.json`: Topic summaries and Mermaid diagram source strings.
* **Calendar-Aware Orchestrator:** Update [`orchestrator.py`](file:///c:/Users/Manoj/Documents/GitHub/LinkedIn%20Agent/orchestrator.py) to route data sources based on current weekday and time slot.

---

### Phase 2: LLM Provider Abstraction & Fallback Routing
* **Provider Agnostic Router:** Replace direct DeepSeek API calls across all agents with a unified `llm_router.py` supporting:
  * Primary: DeepSeek Chat (`deepseek-chat`)
  * Secondary Fallback: OpenAI (`gpt-4o-mini` / `gpt-4o`)
  * Tertiary Fallback: Anthropic (`claude-3-5-sonnet`)
* **Retries & Rate Limits:** Add exponential backoff, circuit breaking, and response validation.

---

### Phase 3: Multi-Template Writer Prompt Engine
* **Format-Specific Prompts in [`writer_agent.py`](file:///c:/Users/Manoj/Documents/GitHub/LinkedIn%20Agent/writer_agent.py):**
  * **Coding Challenge:** Includes fenced Markdown code blocks, sample Input/Output, $O(n)$ complexity challenge, and comment CTA.
  * **Interview Q:** Includes company tags and comparative concept tables.
  * **Resume Roast:** ❌ Mistakes vs. ✅ Solutions checklists.
  * **Tech News:** Includes explicit **AdvaitaCode Career Insight: Why a Student Should Care**.

---

### Phase 4: Semantic Deduplication & Placement Evaluator
* **Semantic Vector Deduplication:** Replace string penalty in [`ranking_approval_agent.py`](file:///c:/Users/Manoj/Documents/GitHub/LinkedIn%20Agent/ranking_approval_agent.py) with embedding-based cosine similarity to prevent posting repetitive topics.
* **Placement Scoring Weights in [`relevance_agent.py`](file:///c:/Users/Manoj/Documents/GitHub/LinkedIn%20Agent/relevance_agent.py):**
  * `placement_utility` (35%): Direct relevance to interview clearing and skill building.
  * `shareability_save_value` (35%): Save/share potential for students.
  * `engagement_potential` (20%): Ability to generate comments (e.g., solution drops).
  * `timeliness_relevance` (10%): Freshness of trend.

---

### Phase 5: Multi-Media Visual Asset Generator
* **Syntax-Highlighted Code Cards:** Enhance [`diagram_generator.py`](file:///c:/Users/Manoj/Documents/GitHub/LinkedIn%20Agent/diagram_generator.py) using Pygments/Carbon API to convert Python/Java/C++/SQL snippets into dark-theme graphic cards.
* **System Design Renderer:** Automatic Mermaid.js to PNG/SVG conversion for System Design Sunday architecture posts.
* **LinkedIn PDF Carousel Exporter:** Convert multi-step learning roadmaps into downloadable 1080x1350 PDF carousels.

---

## 5. Multi-Layer Topic & News Deduplication Architecture

To guarantee the automated agent **never creates or posts about the same news story twice**, the system implements a **4-Layer Anti-Duplication Shield** spanning database checks, semantic AI embeddings, entity tracking, and angle validation.

```mermaid
flowchart TD
    A[Discovered News Item] --> L1[Layer 1: Database URL & Title Hash Filter]
    L1 -- Clean --> L2[Layer 2: Semantic Vector Embedding Similarity]
    L2 -- Similarity < 0.78 --> L3[Layer 3: Named Entity & Event Ledger]
    L3 -- Unseen Event --> L4[Layer 4: Angle Differentiation Check]
    L4 -- Unique Angle --> PASS[Approved for Pipeline]
    
    L1 -- Match Found --> REJ[Suppress & Discard Duplicate]
    L2 -- Similarity >= 0.78 --> REJ
    L3 -- Event Covered < 14d --> REJ
    L4 -- Duplicate Angle --> REJ
```

### Layer 1: Database URL & Normalized Title Hash Check
* **Lookback Window:** 60 Days.
* **Mechanism:** Before scoring any discovered news item, query `topics` and `published_posts` for:
  1. **Exact URL match** (canonical URL normalization).
  2. **Normalized Title Hash** (lowercased, stripped of punctuation, numbers, and stop-words).
* **Action:** Immediate discard if matched.

### Layer 2: Semantic Vector Embedding Similarity Check (Cosine Threshold)
* **Problem Solved:** Prevents reporting the same event written by different outlets (e.g., *"OpenAI releases GPT-4o"* vs *"Sam Altman unveils new multimodal model with voice"*).
* **Mechanism:**
  1. Compute dense vector embeddings for incoming `title + summary` using `text-embedding-3-small` or local Sentence-Transformers.
  2. Perform cosine similarity search against the vector storage of all posts created or published in the last 30 days.
* **Threshold Rule:** If Cosine Similarity $> 0.78$, flag as a duplicate story.

### Layer 3: Named Entity & Event Ledger (`covered_events` DB Table)
* **Problem Solved:** Prevents repetitive coverage of ongoing tech sagas unless there is a true milestone update.
* **Mechanism:** Extract Named Entities & Events (e.g., `Entity: Anthropic`, `Event: Claude 3.5 Sonnet Release`).
* **Ledger Check:** If the `(Entity, Event)` pair has been covered in the last 14 days, suppress re-creation.

### Layer 4: Angle Differentiation Validator
* **Mechanism:** If a major breaking story receives a genuine follow-up update, allow re-creation **only if** `content_strategy_agent.py` generates a non-overlapping angle (e.g., Day 1: News Announcement $\rightarrow$ Day 4: Hands-on Student Interview Questions).
* **Validation:** If the proposed post angle overlaps $> 70\%$ with the prior post's angle, reject the draft.

