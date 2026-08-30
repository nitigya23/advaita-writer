# 🚀 24/7 Autonomous LinkedIn Posting Setup Guide (100% Free)

This setup allows your AI LinkedIn Agent to automatically post **3 times a day** (9:00 AM, 3:00 PM, 9:00 PM IST) **even when your laptop is completely powered off**.

---

## 🏛️ Architecture Overview

```text
GitHub Actions Cloud Runner (24/7 Free Cron)
  ├── Triggers at 9:00 AM, 3:00 PM, 9:00 PM IST
  ├── Fetches Top Masterclass Drafts & Generates Visual Graphics
  ├── Attaches First-Comment Booster
  ├── Posts to Make.com Webhook -> Advaitacode LinkedIn Page
  └── Records Transaction in PostgreSQL Database
```

---

## ⚡ 3-Minute Setup Instructions

### Step 1: Push Project to GitHub
1. Open terminal in `C:\Users\DELL\OneDrive\Desktop\LinkedIn Agent`
2. Initialize git repository & push to your private GitHub repository:
```bash
git init
git add .
git commit -m "Add 24/7 Autonomous 3x Daily Cloud Posting Agent"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
git push -u origin main
```

---

### Step 2: Add Secrets to GitHub Repository
1. Go to your GitHub Repository -> **Settings** -> **Secrets and variables** -> **Actions**.
2. Click **New repository secret** and add the following 2 secrets:

| Secret Name | Value |
| :--- | :--- |
| `MAKE_WEBHOOK_URL` | `https://hook.eu1.make.com/gdpqcdkfecvexqzwygbs1kl7j0ccce57` |
| `DATABASE_URL` | *Your PostgreSQL database connection string* |

---

### Step 3: Test Run from GitHub UI
1. Go to your GitHub Repository -> **Actions** tab.
2. Click **24/7 Autonomous LinkedIn Posting Agent (3x Daily)** on the left sidebar.
3. Click **Run workflow** -> **Run workflow**.

---

## ⏰ Automated Daily Schedule (IST)

| Slot | Time (IST) | Topic Focus | Visual Theme |
| :--- | :--- | :--- | :--- |
| **Morning** | **9:00 AM IST** | Industry News & AI Breakthroughs | Deep Navy (`#0B1A33`) |
| **Afternoon** | **3:00 PM IST** | System Design & Architecture | Velvet Purple (`#22123B`) |
| **Evening** | **9:00 PM IST** | Operational Lessons & Founder Insights | Sea Green Teal (`#0C4A42`) |

---

* **Cost**: $0.00 / Month  
* **Laptop Requirement**: **Zero (Runs 100% in the cloud)**
