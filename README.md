# LinkedIn Post Generator

An AI-powered content pipeline that automatically discovers trending topics, scores them for relevance, generates branded LinkedIn posts, and creates matching visual assets (infographics, quote cards, and hybrid AI slides). 

## Features
- **Trending Topic Discovery**: Pulls news from external RSS feeds.
- **Relevance Scoring**: Evaluates each topic based on AI relevance, business fit, viral potential, and target audience fit using DeepSeek AI.
- **Automated Drafting**: Generates LinkedIn post drafts utilizing a predefined 6-part brand structure (Hook -> Insight -> Why it matters -> How to use it -> Advaita perspective -> CTA).
- **Brand Alignment**: Automatically checks drafts against brand guidelines.
- **Visual Asset Generation**: Generates 3 styles of professional visual assets automatically (Pollinations AI + Image Manipulation via Pillow).
- **Streamlit Dashboard**: A user-friendly web interface to review pending drafts, edit text, regenerate images, approve content, and mark posts as published.

## Prerequisites
- **Python 3.10+**
- **PostgreSQL** Database 
- DeepSeek API Key

## Setup Instructions

1. **Clone the Repository**
   Download or clone the codebase to your local machine.

2. **Install Dependencies**
   Open a terminal in the project directory and run:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure Environment Variables**
   Create a `.env` file in the root directory (you can use `.env.example` as a template if one exists) and add your keys:
   ```env
   DEEPSEEK_API_KEY=your_deepseek_api_key_here
   DATABASE_URL=postgres://user:password@localhost:5432/advaita_db
   ```
   *(Note: Ensure your PostgreSQL database is running and the URL is correct.)*

4. **Initialize the Database**
   You can run the schema setup to build the database tables:
   ```bash
   psql -U your_username -d advaita_db -f schema.sql
   ```

## Running the Dashboard

To launch the web interface where you can review, edit, and approve posts:
```bash
python -m streamlit run dashboard.py
```
This will open the dashboard in your default web browser (usually at `http://localhost:8501`).

## Background Agents
The system consists of autonomous agents that should be run on a schedule (e.g., via cron) to populate the database with fresh content:
- `python discovery_agent.py` - Fetches new topics
- `python relevance_agent.py` - Scores topics
- `python content_strategy_agent.py` - Assigns an angle to top-scoring topics
- `python writer_agent.py` - Drafts the actual post
- `python brand_alignment_agent.py` - Checks the draft against brand guidelines
- `python ranking_approval_agent.py` - Final check before sending to the dashboard
