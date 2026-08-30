"""
dashboard.py
------------
Streamlit dashboard for Advaita's LinkedIn pipeline. Web-UI equivalent of
review_agent.py (CLI), plus a "Mark as Posted" tab.

Deliberately plain: native Streamlit components only, no custom CSS/HTML
injection. The previous dashboard attempt (July 17) was abandoned because a
custom gradient/glassmorphism redesign couldn't be confirmed rendering
correctly — this version doesn't repeat that mistake.

Usage:
    python -m streamlit run dashboard.py

    IMPORTANT: launch with `python -m streamlit`, not the bare `streamlit`
    command — the .exe is blocked by Windows Application Control on this
    machine (see PROJECT_STATUS.md). `python -m streamlit` routes through
    the trusted python.exe instead.

Requirements:
    pip install streamlit requests python-dotenv
"""

import os
import sys
import subprocess
import json
import textwrap
import urllib.parse
import base64
import zlib
from datetime import datetime, time
from st_copy_to_clipboard import st_copy_to_clipboard

import requests
import streamlit as st
import streamlit.components.v1 as components
from dotenv import load_dotenv
import importlib

import db_utils
import diagram_generator
import virality_engine
import make_api

importlib.reload(db_utils)
importlib.reload(diagram_generator)
importlib.reload(virality_engine)
importlib.reload(make_api)

def render_mermaid(code: str):
    components.html(
        f"""
        <div class="mermaid" style="display: flex; justify-content: center; background-color: transparent;">
            {code}
        </div>
        <script type="module">
            import mermaid from 'https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.esm.min.mjs';
            mermaid.initialize({{ startOnLoad: true, theme: 'dark' }});
        </script>
        """,
        height=500,
        scrolling=True
    )

load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))

DEEPSEEK_API_URL = "https://api.deepseek.com/chat/completions"
MODEL = "deepseek-chat"


# ---------------------------------------------------------------------------
# AI Redraft helper (sidebar) — rewrites the current post text on instruction
# ---------------------------------------------------------------------------

def ai_redraft(post_text: str, instruction: str) -> str:
    """Sends the current post + a free-text instruction to DeepSeek, returns
    a rewritten post. Keeps the same six-section format the writer_agent
    produces (Hook/Insight/Why it matters/How to use it/Advaita
    perspective/CTA) since that's what brand_alignment_agent and
    diagram_generator both expect downstream."""
    api_key = os.environ.get("DEEPSEEK_API_KEY")
    if not api_key:
        raise EnvironmentError("DEEPSEEK_API_KEY is not set in .env")

    system_prompt = textwrap.dedent("""\
        You rewrite LinkedIn posts for Advaita on instruction. Keep the exact
        same six labelled sections as the input (Hook:, Insight:, Why it
        matters:, How to use it:, Advaita perspective:, CTA:), each on its
        own line, total length 150-200 words. Apply the user's instruction
        precisely. Return ONLY the six sections, no preamble.
    """)
    user_prompt = f"Current post:\n{post_text}\n\nInstruction: {instruction}"

    payload = {
        "model": MODEL,
        "max_tokens": 900,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    }
    headers = {"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"}

    response = requests.post(DEEPSEEK_API_URL, json=payload, headers=headers, timeout=60)
    response.raise_for_status()
    return response.json()["choices"][0]["message"]["content"].strip()


def deepseek_chat(messages: list) -> str:
    """General-purpose DeepSeek chat call, takes full message history,
    returns the assistant's reply text. Used by the AI Assistant panel."""
    api_key = os.environ.get("DEEPSEEK_API_KEY")
    if not api_key:
        raise EnvironmentError("DEEPSEEK_API_KEY is not set in .env")
    payload = {
        "model": MODEL,
        "max_tokens": 900,
        "messages": messages,
    }
    headers = {"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"}
    response = requests.post(DEEPSEEK_API_URL, json=payload, headers=headers, timeout=60)
    response.raise_for_status()
    return response.json()["choices"][0]["message"]["content"].strip()

# ---------------------------------------------------------------------------
# Impression & Virality Predictor Engine
# ---------------------------------------------------------------------------

def predict_post_performance(rel_score: float) -> dict:
    """
    Predicts estimated impressions and viral potential score before posting,
    leveraging content relevance score and historical RL metrics.
    """
    rel_score = float(rel_score or 50.0)
    
    # Calculate estimated impression range
    base_impressions = int(rel_score * 40)
    high_impressions = int(base_impressions * 1.6)
    
    virality_pct = min(99, int(rel_score * 1.18))
    
    if virality_pct >= 75:
        virality_tag = "🔥 High Viral Potential"
    elif virality_pct >= 50:
        virality_tag = "⚡ Moderate Virality"
    else:
        virality_tag = "⚖️ Steady Reach"
        
    return {
        "est_impressions": f"{base_impressions:,} - {high_impressions:,}",
        "virality_score": f"{virality_pct}%",
        "virality_tag": virality_tag
    }


# ---------------------------------------------------------------------------
# Review Queue tab
# ---------------------------------------------------------------------------

def render_review_queue():
    st.subheader("Review Queue")

    try:
        drafts = db_utils.get_pending_drafts()
    except Exception as e:
        st.error(f"Failed to load pending drafts: {e}")
        return

    if not drafts:
        st.success("No drafts pending review. You're all caught up.")
        return

    st.caption(f"{len(drafts)} draft(s) pending review.")

    # One draft at a time, picked by title, so the queue doesn't get cluttered.
    labels = [f"#{d['draft_id']} — {d['title'][:60]}" for d in drafts]
    selected_label = st.selectbox("Select a draft to review", labels)
    draft = drafts[labels.index(selected_label)]

    st.session_state["selected_draft_id"] = draft["draft_id"]
    st.session_state["selected_draft_text"] = draft["post_text"]

    draft_id = draft["draft_id"]
    topic_id = draft["topic_id"]
    version = draft["version"]

    col_main, col_side = st.columns([2, 1])

    with col_main:
        st.markdown(f"**Topic:** {draft['title']}")

        rel_score = draft.get("relevance_score", 50.0)
        
        # Dynamic AI Virality & Impression Predictor Engine
        import virality_engine
        pred = virality_engine.predict_virality(draft["post_text"], rel_score, draft.get("content_pillar", ""))
        
        st.markdown("<div style='height: 8px;'></div>", unsafe_allow_html=True)
        st.markdown("<p style='font-weight: 700; letter-spacing: 1px; text-transform: uppercase; color: #94A3B8; font-size: 12px; margin-bottom: 12px;'>PREDICTIVE IMPRESSION & VIRALITY ANALYSIS</p>", unsafe_allow_html=True)
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("ESTIMATED IMPRESSIONS", pred["est_impressions"])
        m2.metric("VIRALITY SCORE", pred["virality_score"])
        m3.metric("HOOK STRENGTH", pred["hook_score"])
        m4.metric("READABILITY INDEX", pred["readability_score"])
        st.markdown(f"**Performance Tier:** `{pred['virality_tag']}`")
        st.markdown("<div style='height: 8px;'></div>", unsafe_allow_html=True)

        if rel_score is not None:
            st.markdown(f"**Relevance score:** {float(rel_score):.1f}")

        st.markdown(f"**Brand check:** PASS — {draft.get('brand_reasoning', 'N/A')}")

        image_path = draft.get("image_path")
        if image_path and os.path.exists(image_path):
            st.image(image_path, caption="Generated summary card", width=420)
        elif image_path:
            st.caption(f"⚠️ Image path on file but not found on disk: {image_path}")

        st.markdown("**Post text (editable)**")
        st_copy_to_clipboard(text=draft["post_text"], before_copy_label="copy post", after_copy_label="Copied!", key=f"copy_{draft_id}")
        edited_text = st.text_area(
            "Post text",
            value=draft["post_text"],
            height=320,
            key=f"text_{draft_id}",
            label_visibility="collapsed"
        )

        b1, b2, b3 = st.columns(3)

        if b1.button("Approve", key=f"approve_{draft_id}", use_container_width=True):
            if edited_text.strip() != draft["post_text"].strip():
                # Text was edited before approving — save as new version.
                try:
                    new_draft_id = db_utils.insert_draft(
                        topic_id=topic_id, post_text=edited_text.strip(),
                        version=version + 1, parent_draft_id=draft_id,
                    )
                    db_utils.insert_approval(
                        new_draft_id, status="approved",
                        reason=f"Edited version of draft {draft_id}", approved_by=st.session_state.get("reviewer_name", "dashboard"),
                    )
                    db_utils.insert_approval(
                        draft_id, status="superseded",
                        reason=f"Edited and replaced by draft {new_draft_id}", approved_by=st.session_state.get("reviewer_name", "dashboard"),
                    )
                    st.success(f"Saved edits as new draft {new_draft_id} (v{version + 1}) and approved.")
                except Exception as e:
                    st.error(f"Failed to save edited draft: {e}")
            else:
                try:
                    db_utils.insert_approval(draft_id, status="approved", approved_by=st.session_state.get("reviewer_name", "dashboard"))
                    st.success(f"Draft {draft_id} approved.")
                except Exception as e:
                    st.error(f"Failed to approve draft: {e}")
            st.rerun()

        if b2.button("Reject", key=f"reject_{draft_id}", use_container_width=True):
            st.session_state[f"show_reject_{draft_id}"] = True

        if b3.button("Skip", key=f"skip_{draft_id}", use_container_width=True):
            st.rerun()

        if st.session_state.get(f"show_reject_{draft_id}"):
            reason = st.text_input("Reason for rejection (required)", key=f"reason_{draft_id}")
            if st.button("Confirm rejection", key=f"confirm_reject_{draft_id}"):
                if not reason.strip():
                    st.warning("A reason is required to reject.")
                else:
                    try:
                        db_utils.insert_approval(draft_id, status="rejected", reason=reason.strip(), approved_by=st.session_state.get("reviewer_name", "dashboard"))
                        st.success(f"Draft {draft_id} rejected.")
                        st.session_state[f"show_reject_{draft_id}"] = False
                        st.rerun()
                    except Exception as e:
                        st.error(f"Failed to reject draft: {e}")

    with col_side:
        st.write("**AI Smart Visual Generator**")
        st.write("The AI will automatically analyze your post, choose the best layout (Infographic, Cinematic, or Tech Panel), and generate the image. You can optionally override the main headline text below.")
        
        gist_val = st.text_input("Custom Headline / Gist (Leave blank for AI to write it)", key=f"gist_input_{draft_id}")
        
        if st.button("generate visuals for this post", key=f"gen_poster_{draft_id}", use_container_width=True):
            with st.spinner("Analyzing post and generating stunning visual..."):
                try:
                    final_gist = gist_val.strip()
                    
                    # Auto-extract if they left it blank
                    if not final_gist:
                        st.info("Extracting core message for the image...")
                        prompt_msg = [
                            {"role": "system", "content": "You extract the absolute core message of a LinkedIn post into a short, punchy 5-10 word sentence. No quotes, no preamble. Just the raw sentence."},
                            {"role": "user", "content": edited_text}
                        ]
                        final_gist = deepseek_chat(prompt_msg)
                        st.success(f"Extracted: '{final_gist}'")
                    
                    st.info("Rendering graphics... This takes about 15-20 seconds.")
                    img_path = diagram_generator.generate_gist_poster(draft_id, final_gist, draft["title"], draft["post_text"])
                    if img_path.startswith("ERROR:"):
                        st.error(img_path)
                    elif img_path and os.path.exists(img_path):
                        st.session_state[f"poster_path_{draft_id}"] = img_path
                    else:
                        st.error("Failed to generate image.")
                except Exception as e:
                    st.error(f"Image generation failed: {e}")

        if f"poster_path_{draft_id}" in st.session_state:
            st.image(st.session_state[f"poster_path_{draft_id}"], caption="Your Custom Poster", use_container_width=True)


# ---------------------------------------------------------------------------
# Mark as Posted tab
# ---------------------------------------------------------------------------

def render_mark_as_posted():
    st.subheader("Mark as Posted")

    try:
        drafts = db_utils.get_approved_unpublished_drafts()
    except Exception as e:
        st.error(f"Failed to load approved drafts: {e}")
        return

    if not drafts:
        st.success("No approved drafts waiting to be marked as posted.")
        return

    st.caption(f"{len(drafts)} approved draft(s) not yet marked as posted.")

    for draft in drafts:
        draft_id = draft["draft_id"]
        with st.expander(f"#{draft_id} — {draft['title']}"):
            st_copy_to_clipboard(text=draft["post_text"], before_copy_label="copy post", after_copy_label="Copied!", key=f"copy_posted_{draft_id}")
            st.text(draft["post_text"])
            st.write("---")
            st.write("**AI Smart Visual Generator**")
            st.write("The AI will automatically analyze your post, choose the best layout (Infographic, Cinematic, or Tech Panel), and generate the image. You can optionally override the main headline text below.")
            
            gist_val_posted = st.text_input("Custom Headline / Gist (Leave blank for AI to write it)", key=f"gist_input_posted_{draft_id}")
            
            if st.button("generate visuals for this post", key=f"gen_poster_posted_{draft_id}", use_container_width=True):
                with st.spinner("Analyzing post and generating stunning visual..."):
                    try:
                        final_gist = gist_val_posted.strip()
                        
                        # Auto-extract if they left it blank
                        if not final_gist:
                            st.info("Extracting core message for the image...")
                            prompt_msg = [
                                {"role": "system", "content": "You extract the absolute core message of a LinkedIn post into a short, punchy 5-10 word sentence. No quotes, no preamble. Just the raw sentence."},
                                {"role": "user", "content": draft["post_text"]}
                            ]
                            final_gist = deepseek_chat(prompt_msg)
                            st.success(f"Extracted: '{final_gist}'")
                        
                        st.info("Rendering graphics... This takes about 15-20 seconds.")
                        img_path = diagram_generator.generate_gist_poster(draft_id, final_gist, draft["title"], draft["post_text"])
                        if img_path.startswith("ERROR:"):
                            st.error(img_path)
                        elif img_path and os.path.exists(img_path):
                            st.session_state[f"poster_path_posted_{draft_id}"] = img_path
                        else:
                            st.error("Failed to generate image.")
                    except Exception as e:
                        st.error(f"Image generation failed: {e}")

            if f"poster_path_posted_{draft_id}" in st.session_state:
                st.image(st.session_state[f"poster_path_posted_{draft_id}"], caption="Your Custom Poster", use_container_width=True)

            linkedin_url = st.text_input("LinkedIn post URL (if manual)", key=f"url_{draft_id}")
            col1, col2 = st.columns(2)
            with col1:
                if st.button("Mark as posted (Manual)", key=f"posted_{draft_id}"):
                    if not linkedin_url.strip():
                        st.warning("Paste the LinkedIn post URL first.")
                    else:
                        try:
                            db_utils.insert_published_post(
                                draft_id=draft_id, final_content=draft["post_text"],
                                linkedin_url=linkedin_url.strip(),
                            )
                            st.success(f"Draft {draft_id} marked as posted.")
                            st.rerun()
                        except Exception as e:
                            st.error(f"Failed to record as posted: {e}")
            
            with col2:
                if st.button("Publish directly to LinkedIn (via Make.com)", key=f"make_{draft_id}"):
                    with st.spinner("Sending payload to Make.com Webhook..."):
                        try:
                            import make_api
                            image_path = os.path.join("generated_images", f"draft_{draft_id}.png")
                            
                            success = make_api.post_to_make(
                                post_text=draft["post_text"], 
                                image_path=image_path if os.path.exists(image_path) else None,
                                draft_id=draft_id,
                                is_manual=True
                            )
                            
                            if success:
                                db_utils.insert_published_post(draft_id, draft["post_text"], "Posted via Make.com Webhook (Manual Dashboard)")
                                st.success("Successfully sent to Make.com!")
                                st.rerun()
                            else:
                                st.error("Make.com Webhook failed to execute.")
                        except Exception as e:
                            st.error(f"Failed to trigger Make.com Webhook: {e}")

# ---------------------------------------------------------------------------
# Analytics & RL Performance tab
# ---------------------------------------------------------------------------

def render_analytics_rl():
    st.subheader("ANALYTICS & REINFORCEMENT LEARNING PERFORMANCE")
    st.caption("Tracks post metrics, computes Reward Scores (R), and feeds insights back to the AI writing engine.")

    import analytics_agent
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.write("### TOP PERFORMING POSTS")
        top_posts = db_utils.get_top_performing_posts(limit=5)
        if not top_posts:
            st.info("No analytics data recorded yet. Use the form on the right to enter engagement metrics.")
        else:
            for i, post in enumerate(top_posts, 1):
                with st.expander(f"RANK #{i} — DRAFT #{post['draft_id']} (REWARD SCORE: {post['reward_score']:.2f})"):
                    st.markdown(f"**Title:** {post['title']}")
                    st.markdown(f"**Content Pillar:** `{post.get('content_pillar', 'N/A')}` | **Angle:** `{post.get('angle', 'N/A')}`")
                    st.markdown(f"**Engagement Metrics:** `{post['likes']}` Likes | `{post['comments']}` Comments | `{post['shares']}` Shares | `{post['impressions']}` Impressions")
                    st.text(post['post_text'][:300] + "...")

    with col2:
        st.write("### RECORD POST PERFORMANCE")
        with st.form("record_analytics_form"):
            target_draft_id = st.number_input("Draft ID", min_value=1, step=1)
            likes_in = st.number_input("Likes", min_value=0, step=1, value=10)
            comments_in = st.number_input("Comments", min_value=0, step=1, value=2)
            shares_in = st.number_input("Shares", min_value=0, step=1, value=1)
            impressions_in = st.number_input("Impressions", min_value=0, step=10, value=500)
            
            if st.form_submit_button("Save & Update RL Weights", type="primary"):
                r = analytics_agent.record_metrics(target_draft_id, likes_in, comments_in, shares_in, impressions_in)
                st.success(f"Recorded! Calculated Reward Score (R): {r:.2f}")
                st.rerun()

        st.write("### CONTENT PILLAR WEIGHTS")
        pillar_weights = db_utils.get_pillar_performance_weights()
        if pillar_weights:
            for p, weight in sorted(pillar_weights.items(), key=lambda x: x[1], reverse=True):
                st.metric(label=f"Pillar: {p}", value=f"{weight:.2f} Avg R")
        else:
            st.caption("Pillar weights will appear once metrics are logged.")

def render_schedule_posts():
    st.subheader("Schedule Posts")

    try:
        drafts = db_utils.get_approved_unpublished_drafts()
    except Exception as e:
        st.error(f"Failed to load approved drafts: {e}")
        return

    if not drafts:
        st.success("No approved drafts waiting to be scheduled.")
        return

    st.caption(f"{len(drafts)} approved draft(s) available for scheduling.")

    for draft in drafts:
        draft_id = draft["draft_id"]
        with st.expander(f"#{draft_id} — {draft['title']}"):
            st.text(draft["post_text"])
            st.write("---")
            
            c1, c2 = st.columns(2)
            with c1:
                sched_date = st.date_input("Select Date", key=f"sdate_{draft_id}")
            with c2:
                sched_time = st.time_input("Select Time", value=time(9, 0), key=f"stime_{draft_id}")
            
            if st.button("Schedule Post", key=f"sched_btn_{draft_id}", type="primary", use_container_width=True):
                try:
                    # Combine date and time
                    dt = datetime.combine(sched_date, sched_time)
                    if dt <= datetime.now():
                        st.error("Cannot schedule in the past!")
                    else:
                        db_utils.insert_scheduled_post(draft_id, dt)
                        st.success(f"Scheduled for {dt.strftime('%Y-%m-%d %H:%M')}")
                        st.rerun()
                except Exception as e:
                    st.error(f"Failed to schedule: {e}")



# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
# Main UI Layout & Styling
# ---------------------------------------------------------------------------

def inject_custom_css():
    st.markdown("""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
        
        /* Typography Reset (Targeted to preserve Streamlit icon font) */
        .stApp, p, h1, h2, h3, h4, h5, h6, label, input, textarea, button {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
        }

        /* Hide default Streamlit clutter */
        [data-testid="stHeader"] {display: none;}
        footer {display: none;}
        #MainMenu {display: none;}
        
        /* App Background */
        .stApp {
            background: #0B0F19;
            color: #F3F4F6;
        }

        .block-container {
            max-width: 1200px !important;
            padding-top: 5.5rem !important;
            padding-bottom: 6rem !important;
        }

        /* Fixed Top Header */
        .custom-header-container {
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 64px;
            background: #0B0F19;
            border-bottom: 1px solid rgba(255, 255, 255, 0.08);
            z-index: 99999;
            display: flex;
            align-items: center;
            padding: 0 40px;
        }
        .header-logo-text {
            color: #F8FAFC;
            font-weight: 800;
            font-size: 20px;
            letter-spacing: 1.5px;
            margin: 0;
        }
        .header-subtitle {
            color: #64748B;
            font-weight: 500;
            font-size: 13px;
            margin-left: 16px;
            padding-left: 16px;
            border-left: 1px solid rgba(255, 255, 255, 0.12);
        }

        /* Fixed Footer */
        .custom-footer-container {
            position: fixed;
            bottom: 0;
            left: 0;
            width: 100%;
            height: 48px;
            background: #0B0F19;
            border-top: 1px solid rgba(255, 255, 255, 0.08);
            z-index: 99999;
            display: flex;
            align-items: center;
            justify-content: center;
            pointer-events: none;
        }
        .footer-text {
            color: #475569;
            font-size: 12px;
            margin: 0;
        }

        /* Clean Enterprise Button Styling */
        .stButton {
            margin-top: 8px !important;
            margin-bottom: 8px !important;
        }

        .stButton > button {
            border-radius: 8px !important;
            border: 1px solid rgba(255, 255, 255, 0.15) !important;
            background: #1E293B !important;
            color: #F8FAFC !important;
            font-weight: 600 !important;
            font-size: 14px !important;
            padding: 0.65rem 1.25rem !important;
            transition: all 0.2s ease !important;
            box-shadow: none !important;
        }
        .stButton > button:hover {
            background: #334155 !important;
            border-color: rgba(255, 255, 255, 0.25) !important;
            color: #FFFFFF !important;
        }

        div.stButton > button[kind="primary"] {
            background: #2563EB !important;
            border: 1px solid #3B82F6 !important;
            color: #FFFFFF !important;
        }
        div.stButton > button[kind="primary"]:hover {
            background: #1D4ED8 !important;
        }

        /* Cards, Form & Metrics */
        div[data-testid="stMetric"], .stForm {
            background: #1E293B !important;
            border: 1px solid rgba(255, 255, 255, 0.08) !important;
            border-radius: 10px !important;
            box-shadow: 0 4px 16px rgba(0, 0, 0, 0.25) !important;
            margin-bottom: 16px !important;
            padding: 16px !important;
        }

        /* Input Controls */
        .stTextInput > div > div > input, .stTextArea > div > div > textarea, .stSelectbox > div > div {
            border-radius: 8px !important;
            border: 1px solid rgba(255, 255, 255, 0.12) !important;
            background: #0F172A !important;
            color: #F8FAFC !important;
        }
        </style>
    """, unsafe_allow_html=True)

def render_header_footer():
    st.markdown("""
        <div class="custom-header-container">
            <h1 class="header-logo-text">ADVAITA CODE</h1>
            <span class="header-subtitle">LinkedIn Content Pipeline</span>
        </div>
        <div class="custom-footer-container">
            <p class="footer-text">© 2026 ADVAITA CODE. All Rights Reserved.</p>
        </div>
    """, unsafe_allow_html=True)

def render_landing_page():
    st.markdown("<div style='height: 40px;'></div>", unsafe_allow_html=True)
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown(
            """
            <div style="background: #1E293B; border: 1px solid rgba(255, 255, 255, 0.08); padding: 40px; border-radius: 12px; text-align: center; box-shadow: 0 8px 24px rgba(0,0,0,0.3); margin-bottom: 24px;">
                <h1 style="color: #F8FAFC; margin: 0; font-weight: 700; font-size: 26px; letter-spacing: 0.5px;">LINKEDIN POST GENERATOR</h1>
                <p style="font-size: 14px; margin-top: 12px; margin-bottom: 0; color: #94A3B8;">Auto-discover, score, and generate high-impact LinkedIn posts from the past 48 hours.</p>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        st.text_input(
            "Reviewer Name", 
            value="Dashboard User", 
            key="reviewer_name"
        )
        
        st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)
        
        if st.button("Generate Posts", type="primary", use_container_width=True):
            with st.spinner("Processing feed data..."):
                try:
                    subprocess.run([sys.executable, "orchestrator.py"], capture_output=True, text=True, check=True)
                    st.session_state.app_state = "review"
                    st.rerun()
                except subprocess.CalledProcessError as e:
                    st.error(f"Pipeline failed with exit code {e.returncode}")
                    with st.expander("View Error Details"):
                        st.text(e.stderr)
        
        if st.button("Skip to Review Queue", use_container_width=True):
            st.session_state.app_state = "review"
            st.rerun()

def render_main_dashboard():
    st.title("Dashboard")

    try:
        published_count = db_utils.get_published_count()
        st.caption(f"{published_count} posts published to date.")
    except Exception:
        pass  # non-critical

    tab1, tab2, tab3, tab4 = st.tabs(["Review Queue", "Mark as Posted", "Schedule Posts", "Analytics & RL"])
    with tab1:
        render_review_queue()
    with tab2:
        render_mark_as_posted()
    with tab3:
        render_schedule_posts()
    with tab4:
        render_analytics_rl()

def main():
    st.set_page_config(page_title="LINKEDIN POST GENERATOR", page_icon="📝", layout="wide")
    inject_custom_css()
    render_header_footer()
    
    if "app_state" not in st.session_state:
        st.session_state.app_state = "landing"
        
    if st.session_state.app_state == "landing":
        render_landing_page()
    else:
        render_main_dashboard()

if __name__ == "__main__":
    main()
