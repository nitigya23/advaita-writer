# Advaita Content Pipeline

An AI-powered automated pipeline for generating, reviewing, and publishing high-quality LinkedIn content with branded visual assets. 

This project uses a multi-agent system to discover topics, align them with brand strategies, draft posts, review them against quality standards, and generate custom accompanying graphics.

## 🚀 Features
- **Multi-Agent Architecture**: Separate agents for Discovery, Strategy, Writing, Review, and Ranking/Approval.
- **Streamlit Review Dashboard**: A custom UI to manually review, edit, regenerate, and approve drafted posts before publishing.
- **Dynamic Image Generation**: Automatically generates branded infographics or Unsplash-backed quote cards using `Pillow`.
- **Database Tracking**: All drafts, iterations, and statuses are stored in a local SQLite database (`content.db`).

---

## 🛠️ Setup & Installation

### 1. Prerequisites
Ensure you have Python 3.10+ installed.

### 2. Install Dependencies
Install the required packages.
```bash
pip install streamlit requests pillow python-dotenv
```

### 3. Environment Variables
Create a `.env` file in the root directory and add your API keys:
```env
DEEPSEEK_API_KEY=your_deepseek_api_key_here
UNSPLASH_ACCESS_KEY=your_unsplash_access_key_here
```
*(Note: DeepSeek is used for all LLM generations. Unsplash is used as a fallback for quote-card background generation).*

### 4. Initialize Assets (First Run Only)
Run the asset downloaders to ensure you have the required fonts and icons for image generation:
```bash
python download_fonts.py
python download_icons.py
```

---

## 💻 How to Use

The workflow is broken down into two main steps: **Generation** and **Review**.

### Step 1: Generate Content (The Pipeline)
Run the main orchestrator script. This triggers the multi-agent pipeline to research, write, and score new LinkedIn posts.
```bash
python orchestrator.py
```
*Generated drafts are automatically saved to the local SQLite database as "pending".*

### Step 2: Review & Approve (The Dashboard)
Launch the Streamlit dashboard to review the pending drafts.
```bash
python -m streamlit run dashboard.py
```
From the dashboard, you can:
- **Approve or Reject** drafts.
- **Edit** the post text manually.
- **Regenerate** with AI (giving the AI specific feedback to fix the tone or angle).
- View automatically parsed post sections (Hook, Insight, etc.).

### Step 3: Generate Images
Image generation can be run standalone to generate visuals for specific drafts, or triggered programmatically. 
```bash
python diagram_generator.py --run-tests
```

---

## 📁 Project Structure

- `orchestrator.py`: The entry point that runs the multi-agent pipeline.
- `dashboard.py`: The Streamlit web interface for reviewing content.
- `diagram_generator.py`: Generates the visual cards (Local branded cards, or Unsplash quote cards).
- `db_utils.py` & `schema.sql`: Handles all database operations.
- `*_agent.py`: The individual AI agents (Discovery, Strategy, Writer, Review, Relevance, Brand Alignment).
- `generated_images/`: Directory where final output graphics are saved.
- `icons/` & `fonts/`: Local assets for the image generator.
