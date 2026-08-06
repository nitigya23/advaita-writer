# Advaita Content Pipeline 🚀

![Python](https://img.shields.io/badge/python-3.10+-blue.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=flat&logo=Streamlit&logoColor=white)
![DeepSeek API](https://img.shields.io/badge/DeepSeek-API-blueviolet)

An AI-powered automated pipeline for generating, reviewing, and publishing high-quality LinkedIn content with branded visual assets. 

This project uses a multi-agent system to discover topics, align them with brand strategies, draft posts, review them against quality standards, and generate custom accompanying graphics.

---

## 🏗️ Architecture Flow

The pipeline operates autonomously through specialized AI agents before hitting the human-in-the-loop review dashboard.

```mermaid
graph TD
    A[Discovery Agent] -->|Raw Topics| B[Relevance Agent]
    B -->|Filtered Topics| C[Content Strategy Agent]
    C -->|Angles & Pillars| D[Writer Agent]
    D -->|Drafts| E[Brand Alignment Agent]
    E -->|Critiques| D
    E -->|Final Drafts| F[Ranking & Approval Agent]
    F -->|Scored Drafts| G[(SQLite Database)]
    G --> H[Streamlit Dashboard]
    H -->|Human Edits / AI Regen| G
    H -->|Approve| I[diagram_generator.py]
    I --> J[Final Post + Graphic]
```

---

## 🛠️ Setup & Installation

Follow these steps precisely to configure the project for the first time.

### 1. Prerequisites
Ensure you have **Python 3.10+** installed on your system.

### 2. Install Dependencies
Install all required libraries for the AI pipeline and the web UI.
```bash
pip install streamlit requests pillow python-dotenv
```

### 3. Environment Variables
Create a file named `.env` in the root directory and add your API keys:
```env
DEEPSEEK_API_KEY=your_deepseek_api_key_here
UNSPLASH_ACCESS_KEY=your_unsplash_access_key_here
```
> **Note:** DeepSeek is the core LLM driving the agents. Unsplash is a fallback API used only if local image generation requires a photo background.

### 4. Initialize Local Assets
Before running image generation, download the required open-source fonts and icons:
```bash
python download_fonts.py
python download_icons.py
```

---

## 💻 Running the Project

The workflow is broken down into two main operations: **Generation** (AI Backend) and **Review** (Human Frontend).

### Step 1: Run the AI Pipeline
This command wakes up all the agents. They will research topics, write drafts, review each other's work, and save the final approved drafts to the local database as `pending`.
```bash
python orchestrator.py
```

### Step 2: Open the Review Dashboard
Launch the Streamlit dashboard to manually review the drafts generated in Step 1.
```bash
python -m streamlit run dashboard.py
```
**Dashboard Features:**
- **Approve/Reject:** Grade the AI's output.
- **Manual Edits:** Tweak the post text directly in the browser.
- **AI Co-pilot:** Ask the AI to regenerate the post with a specific angle (e.g., *"Make it more conversational"*).
- **Structure Preview:** See the post automatically broken down into its logical sections (Hook, Insight, CTA, etc.).

### Step 3: Generate Branded Graphics
The diagram generator takes an approved post and turns it into a branded PNG graphic.
```bash
python diagram_generator.py --run-tests
```
*(Graphics are saved directly to the `/generated_images` folder).*

---

## 📁 Project Structure

| Component | Files | Description |
| :--- | :--- | :--- |
| **Orchestrator** | `orchestrator.py` | The main entry point that triggers the entire agent pipeline. |
| **User Interface** | `dashboard.py` | The Streamlit web interface for human review. |
| **Visual Engine** | `diagram_generator.py` | Renders the text into images (branded cards & quote cards). |
| **Database** | `db_utils.py`, `schema.sql` | Manages the `content.db` SQLite database holding all drafts. |
| **AI Agents** | `*_agent.py` | Individual agents handling specific tasks (Discovery, Writing, etc.). |
| **Assets** | `icons/`, `fonts/` | Local assets used by the visual engine (downloaded via scripts). |
| **Output** | `generated_images/` | The final rendered PNG graphics ready for LinkedIn. |
