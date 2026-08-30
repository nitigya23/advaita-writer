# Agentic AI Implementation Plan: AdvaitaCode Alignment

This implementation plan directly aligns the architectural biases documented in [`docs/biases.md`](file:///c:/Users/Manoj/Documents/GitHub/LinkedIn%20Agent/docs/biases.md) and the strategic 6-phase engineering plan outlined in [`docs/roadmap.md`](file:///c:/Users/Manoj/Documents/GitHub/LinkedIn%20Agent/docs/roadmap.md) into a unified, executable **Agentic AI System**.

---

## Alignment Matrix: Biases $\rightarrow$ Roadmap $\rightarrow$ Agentic Code Components

| Documented Bias ([`biases.md`](file:///c:/Users/Manoj/Documents/GitHub/LinkedIn%20Agent/docs/biases.md)) | Target Roadmap Phase ([`roadmap.md`](file:///c:/Users/Manoj/Documents/GitHub/LinkedIn%20Agent/docs/roadmap.md)) | Agentic AI Implementation Component |
| :--- | :--- | :--- |
| **1. News Tunnel Vision & Scraper Fragility** | **Phase 1:** Dual-Engine Ingestion | `tools/ingestion_tools.py` & `data/evergreen_bank/` (DSA, SQL, Quiz, System Design JSON banks + live hiring scrapers) |
| **7. LLM Vendor Lock-in & Failures** | **Phase 2:** Provider Abstraction | `llm_router.py` (Multi-LLM Router: DeepSeek $\rightarrow$ OpenAI $\rightarrow$ Anthropic with retries & rate-limiting) |
| **3. Rigid 4-Pillar Strategy** & **4. Anti-Code Formatting** | **Phase 3:** Multi-Template Engine | `writer_agent.py` & `prompts/templates/` (20 content formats: DSA code blocks, SQL, MCQs, System Design) |
| **6. Naive String Reranking** & **2. Enterprise B2B Weighting** | **Phase 4:** Semantic Vector Dedupe & Scoring | `tools/vector_dedupe.py` (4-Layer Anti-Duplication Shield: Cosine Similarity $< 0.78$ via local SQLite Vector cache) & `relevance_agent.py` |
| **Visual Assets Limitation** | **Phase 5:** Multi-Media Renderer | `tools/visual_renderer.py` (Pygments dark code graphic cards, Mermaid SVG/PNG engine, PDF carousel exporter) |
| **8. Database Mismatch & No Feedback Loop** & **9. Manual Copy-Paste** | **Phase 6:** API Publishing & Closed Loop | `db_utils.py` update, `tools/linkedin_api.py`, and `analytics_agent.py` (Closed memory feedback loop) |

---

## Technical Reframing & Edge-Case Protection

Rather than simple procedural scripts, the system is built around an **Autonomous Supervisor-Worker Swarm** with ReAct loops, sandboxed execution, and hard safety limits.

### Critical Safety & Architecture Rules:
1. **Code Execution Sandbox Safety (`tools/code_sandbox.py`):** AST validation + 5-second timeout execution limit in an isolated Python/SQLite subprocess to prevent arbitrary file system or network access during automated code verification.
2. **Reflection Loop Convergence (`MAX_REFLECTIONS = 3`):** Reflective feedback between `brand_alignment_agent.py` and `writer_agent.py` is capped at 3 turns to guarantee convergence and prevent infinite LLM token burn.
3. **Local Vector Storage (`data/vector_embeddings.db`):** Lightweight SQLite-backed vector cache storing 30-day post embeddings to evaluate cosine similarity without requiring external vector DB services.
4. **Database Engine Unification:** Native SQLite compatibility layer in `db_utils.py` maintaining schema sync with `schema.sql`.

---

## Complete Multi-Agent System Architecture

```mermaid
flowchart TD
    subgraph Core Agentic Orchestration Layer
        SUP[Supervisor / Orchestrator Agent]
        CAL[Weekly Calendar Router]
        MEM[(Vector Store & Brand Memory)]
    end

    subgraph Phase 1 & 4: Ingestion & Deduplication Swarm
        DISC[Discovery Agent]
        BANK[Evergreen Data Bank JSONs]
        TOOL_SEARCH[Tool: RSS & Hiring Portal Scraper]
        TOOL_VEC[Tool: Cosine Vector Deduplication]
        DISC --> TOOL_SEARCH & BANK & TOOL_VEC
    end

    subgraph Phase 1 & 3: Technical Execution & Verification Swarm
        TECH[Technical Verifier Agent]
        TOOL_PY[Tool: Python Execution Sandbox AST/5s Timeout]
        TOOL_SQL[Tool: SQLite Execution Engine]
        TECH --> TOOL_PY & TOOL_SQL
    end

    subgraph Phase 3 & 5: Creative Writing & Visual Generation Swarm
        WRITE[Multi-Template Writer Agent]
        VIS[Visual Asset Generator Agent]
        TOOL_CARD[Tool: Pygments Code Card Render]
        TOOL_DIAG[Tool: Mermaid Architecture Engine]
        TOOL_PDF[Tool: PDF Carousel Exporter]
        VIS --> TOOL_CARD & TOOL_DIAG & TOOL_PDF
    end

    subgraph Phase 4: Reflection & Alignment Layer
        CRITIC[Reflective Critic Agent Max 3 Turns]
    end

    subgraph Phase 6: Direct Publishing & Learning Loop
        PUB[LinkedIn API Publisher]
        ANALYTICS[Analytics & Closed-Loop Agent]
    end

    SUP --> CAL
    CAL --> DISC
    DISC -->|Candidate Topic / Problem| SUP
    SUP -->|Route Code Problems| TECH
    TECH -->|Verified Solution & Complexity| WRITE
    SUP -->|Route Standard Topics| WRITE
    WRITE -->|Draft Post| VIS
    VIS -->|Draft + Visual Assets| CRITIC
    CRITIC -->|Reflective Critique| WRITE
    CRITIC -->|Approved Output| PUB
    PUB -->|Post URL & Impressions| ANALYTICS
    ANALYTICS -->|Tune Prompts & Weights| MEM
```

---

## Detailed File-by-File Implementation Plan

### Phase 1: Dual-Engine Ingestion Infrastructure & Data Banks

#### [NEW] [data/evergreen_bank/dsa_problems.json](file:///c:/Users/Manoj/Documents/GitHub/LinkedIn%20Agent/data/evergreen_bank/dsa_problems.json)
- Curated collection of DSA problems with code solutions, test cases, and $O(n)$ time/space complexity notes.

#### [NEW] [data/evergreen_bank/sql_problems.json](file:///c:/Users/Manoj/Documents/GitHub/LinkedIn%20Agent/data/evergreen_bank/sql_problems.json)
- SQL queries, schema setups, and interview tricks (e.g. 2nd highest salary, window functions).

#### [NEW] [data/evergreen_bank/quizzes.json](file:///c:/Users/Manoj/Documents/GitHub/LinkedIn%20Agent/data/evergreen_bank/quizzes.json)
- MCQs for computer science fundamentals (OS, DBMS, Computer Networks, OOP).

#### [NEW] [data/evergreen_bank/system_design.json](file:///c:/Users/Manoj/Documents/GitHub/LinkedIn%20Agent/data/evergreen_bank/system_design.json)
- System architecture breakdowns and Mermaid.js diagram source codes.

#### [MODIFY] [discovery_agent.py](file:///c:/Users/Manoj/Documents/GitHub/LinkedIn%20Agent/discovery_agent.py)
- Upgrade feed scrapers to handle company career updates (TCS, Infosys, Google, Microsoft) and fallback seamlessly to `evergreen_bank` based on weekday schedule.

---

### Phase 2: Multi-LLM Provider Abstraction Router

#### [NEW] [llm_router.py](file:///c:/Users/Manoj/Documents/GitHub/LinkedIn%20Agent/llm_router.py)
- Provider-agnostic API wrapper (`completion()`) supporting:
  1. Primary: DeepSeek Chat (`deepseek-chat`)
  2. Fallback 1: OpenAI (`gpt-4o-mini` / `gpt-4o`)
  3. Fallback 2: Anthropic (`claude-3-5-sonnet`)
- Implements exponential backoff, rate limit handling, and JSON schema validation.

---

### Phase 3: Multi-Template Writer Engine & Code Sandbox

#### [NEW] [tools/code_sandbox.py](file:///c:/Users/Manoj/Documents/GitHub/LinkedIn%20Agent/tools/code_sandbox.py)
- Isolated AST-validated runtime to execute Python scripts and SQLite queries, capturing stdout, stderr, and execution time (5s timeout) to verify technical post content safely.

#### [MODIFY] [writer_agent.py](file:///c:/Users/Manoj/Documents/GitHub/LinkedIn%20Agent/writer_agent.py)
- Supports 20 specialized content formats (Daily Coding Challenge, SQL Saturday, System Design Sunday, MCQ Quizzes, Resume Roast, Tech News Explained).
- Relaxes prose restrictions to allow fenced Markdown code blocks, comparison tables, and engagement CTAs.

---

### Phase 4: Vector Deduplication & Reflective Critic

#### [NEW] [tools/vector_dedupe.py](file:///c:/Users/Manoj/Documents/GitHub/LinkedIn%20Agent/tools/vector_dedupe.py)
- 4-layer anti-duplication engine (Database URL Hash $\rightarrow$ Vector Cosine Embedding Similarity $< 0.78$ via SQLite vector cache $\rightarrow$ Named Entity Ledger $\rightarrow$ Angle Differentiation).

#### [MODIFY] [relevance_agent.py](file:///c:/Users/Manoj/Documents/GitHub/LinkedIn%20Agent/relevance_agent.py)
- Update scoring weights for Placement Prep (`placement_utility`: 35%, `shareability_save_value`: 35%, `engagement_potential`: 20%, `timeliness`: 10%).

#### [MODIFY] [brand_alignment_agent.py](file:///c:/Users/Manoj/Documents/GitHub/LinkedIn%20Agent/brand_alignment_agent.py)
- Converts binary PASS/FAIL check into a **Reflective Critic Agent**. Provides precise edit instructions and powers a multi-turn rewrite loop (max 3 turns) with `writer_agent.py`.

---

### Phase 5: Multi-Media Visual Renderer Agent

#### [NEW] [diagram_generator.py](file:///c:/Users/Manoj/Documents/GitHub/LinkedIn%20Agent/diagram_generator.py) (Upgrade) / [tools/visual_renderer.py](file:///c:/Users/Manoj/Documents/GitHub/LinkedIn%20Agent/tools/visual_renderer.py)
- Generate dark-mode syntax highlighted code snippet cards (Pygments/Carbon).
- Render Mermaid.js architecture diagrams into PNG/SVG assets for System Design Sunday.
- Export multi-page PDF carousels (1080x1350) for LinkedIn slide posts.

---

### Phase 6: Direct LinkedIn API & Analytics Closed-Loop

#### [NEW] [tools/linkedin_api.py](file:///c:/Users/Manoj/Documents/GitHub/LinkedIn%20Agent/tools/linkedin_api.py)
- Automated scheduling and posting via LinkedIn OAuth v2 API.

#### [MODIFY] [db_utils.py](file:///c:/Users/Manoj/Documents/GitHub/LinkedIn%20Agent/db_utils.py)
- Unify SQLite & PostgreSQL schema compatibility and create analytics feedback indexing.

---

## Step-by-Step Execution Plan

### Step 1: Core Foundation & Provider Abstraction (Phases 1 & 2)
1. Build `llm_router.py` to eliminate single-point-of-failure API issues.
2. Initialize `data/evergreen_bank/` with JSON datasets (`dsa_problems.json`, `sql_problems.json`, `quizzes.json`, `system_design.json`).
3. Build `tools/code_sandbox.py` to enable AST-validated Python/SQL code execution.

### Step 2: Agent Tooling & Multi-Template Writer (Phases 3 & 4)
1. Implement `tools/vector_dedupe.py` with local vector storage for semantic duplicate prevention.
2. Update `relevance_agent.py` with placement prep scoring weights.
3. Refactor `writer_agent.py` to generate 20 specialized formats with code blocks and MCQs.
4. Upgrade `brand_alignment_agent.py` to serve as a Reflective Critic with max 3-turn loop support.

### Step 3: Visual Rendering & Supervisor Integration (Phases 4 & 5)
1. Upgrade `diagram_generator.py` / `tools/visual_renderer.py` for code graphic cards, Mermaid system design diagrams, and PDF carousels.
2. Refactor `orchestrator.py` into the dynamic Supervisor Agent aligned with the weekly content calendar.

### Step 4: Dashboard & Publishing Loop (Phase 6)
1. Integrate `tools/linkedin_api.py` for automated scheduling/publishing.
2. Update `dashboard.py` with Agent Trace Reflection viewer and weekly calendar view.

---

## Verification Plan

### Automated Verification
```bash
# 1. Test LLM Router Fallbacks
python -c "import llm_router; print(llm_router.complete('Hello'))"

# 2. Test Code Execution Sandbox
python -c "import tools.code_sandbox as sb; print(sb.run_python('print(2+2)'))"

# 3. Test Vector Deduplication
pytest tests/test_vector_dedupe.py

# 4. Test Multi-Turn Reflection Loop
pytest tests/test_reflection_loop.py
```

### Manual Verification
1. Run `python orchestrator.py` and verify calendar-based routing (e.g. SQL Saturday on Saturday, System Design Sunday on Sunday).
2. Launch Streamlit UI (`streamlit run dashboard.py`) to inspect generated visual assets, code cards, and agent reflection logs.
