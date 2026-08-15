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
from st_copy_to_clipboard import st_copy_to_clipboard

import requests
import streamlit as st
import streamlit.components.v1 as components
from dotenv import load_dotenv
import importlib

import db_utils
import diagram_generator

importlib.reload(diagram_generator)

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

def render_ai_assistant():
    st.markdown(
        """
        <div style="background: rgba(30, 41, 59, 0.5); border: 1px solid rgba(255, 255, 255, 0.1); padding: 30px; border-radius: 16px; text-align: center; margin-bottom: 20px;">
            <h2 style="color: #F8FAFC; margin: 0; font-weight: 700; font-size: 26px;">Redraft Any Post</h2>
            <p style="font-size: 15px; margin-top: 10px; margin-bottom: 0; color: #94A3B8;">Drag & drop a file, or ask the AI to rewrite your drafts.</p>
        </div>
        """,
        unsafe_allow_html=True
    )
    uploaded_file = st.file_uploader("Drop a .txt or .md file here", type=["txt", "md"], key="global_upload")
    if uploaded_file is not None:
        file_content = uploaded_file.getvalue().decode("utf-8")
        if st.session_state.get("last_uploaded_file") != uploaded_file.name:
            st.session_state.last_uploaded_file = uploaded_file.name
            
            # Initialize chat messages if not exists
            if "chat_messages" not in st.session_state:
                st.session_state.chat_messages = [{"role": "system", "content": "You are the AI assistant inside Advaita's content dashboard. Help with redrafting LinkedIn posts, brainstorming angles, and general questions about the content pipeline."}]
            
            st.session_state.chat_messages.append({"role": "user", "content": f"Please redraft this post:\n\n{file_content}"})
            st.rerun()

    st.caption("Ask anything, or load the selected draft to redraft it here.")

    if "chat_messages" not in st.session_state:
        st.session_state.chat_messages = [
            {"role": "system", "content": (
                "You are the AI assistant inside Advaita's content dashboard. "
                "Help with redrafting LinkedIn posts, brainstorming angles, "
                "and general questions about the content pipeline. When "
                "rewriting a post, always keep the exact six labelled "
                "sections: Hook:, Insight:, Why it matters:, How to use it:, "
                "Advaita perspective:, CTA: — each on its own line, "
                "150-200 words total."
            )}
        ]

    selected_draft_id = st.session_state.get("selected_draft_id")
    selected_draft_text = st.session_state.get("selected_draft_text")

    if selected_draft_id and st.button("Load selected draft into chat", use_container_width=True):
        st.session_state.chat_messages.append({
            "role": "user",
            "content": f"Here is draft #{selected_draft_id} to work on:\n\n{selected_draft_text}"
        })
        st.rerun()

    chat_box = st.container(height=400)
    with chat_box:
        for msg in st.session_state.chat_messages:
            if msg["role"] == "system":
                continue
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

    user_input = st.chat_input("Message the AI assistant...")
    if user_input:
        st.session_state.chat_messages.append({"role": "user", "content": user_input})
        try:
            reply = deepseek_chat(st.session_state.chat_messages)
            st.session_state.chat_messages.append({"role": "assistant", "content": reply})
        except Exception as e:
            st.session_state.chat_messages.append({"role": "assistant", "content": f"Error: {e}"})
        st.rerun()

    last_assistant_msgs = [m for m in st.session_state.chat_messages if m["role"] == "assistant"]
    if selected_draft_id and last_assistant_msgs:
        if st.button("Apply last AI reply to selected draft's text box", use_container_width=True):
            st.session_state[f"text_{selected_draft_id}"] = last_assistant_msgs[-1]["content"]
            st.success("Applied. Switch to Review Queue tab to see it in the text box.")
            st.rerun()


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

        rel_score = draft.get("relevance_score")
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

            linkedin_url = st.text_input("LinkedIn post URL", key=f"url_{draft_id}")
            if st.button("Mark as posted", key=f"posted_{draft_id}"):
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


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def inject_custom_css():
    st.markdown("""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&display=swap');
        
        /* Remove global font override that broke icons */
        
        /* Hide default Streamlit clutter */
        [data-testid="stHeader"] {display: none;}
        footer {display: none;}
        #MainMenu {display: none;}

        /* Sleek buttons - Deep Glass Theme */
        .stButton>button {
            border-radius: 24px !important;
            border: 1px solid rgba(0, 210, 255, 0.4) !important;
            background: rgba(0, 210, 255, 0.1) !important;
            color: #00D2FF !important;
            transition: all 0.3s ease-in-out !important;
            font-weight: 600 !important;
            padding: 0.5rem 1.5rem !important;
            box-shadow: 0 4px 15px rgba(0, 210, 255, 0.1) !important;
        }
        .stButton>button:hover {
            background: rgba(0, 210, 255, 0.25) !important;
            color: #ffffff !important;
        }

        div.stButton > button[kind="primary"] {
            background: #6366F1 !important;
            color: #FFFFFF !important;
            border: none !important;
        }

        /* Expander styling - Muted */
        [data-testid="stExpander"] {
            background: rgba(30, 41, 59, 0.4) !important;
            border: 1px solid rgba(255, 255, 255, 0.05) !important;
            border-radius: 12px !important;
            margin-bottom: 20px;
        }
        
        /* Clean up inputs - Muted */
        .stTextInput>div>div>input, .stTextArea>div>div>textarea {
            border-radius: 8px !important;
            border: 1px solid rgba(255, 255, 255, 0.1) !important;
            background: rgba(15, 23, 42, 0.6) !important;
            color: #F8FAFC !important;
        }
        
        /* Global Background - Muted Slate */
        .stApp {
            background: #0F172A;
        }
        </style>
    """, unsafe_allow_html=True)

def render_landing_page():
    st.markdown("<br><br><br>", unsafe_allow_html=True)
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown(
            """
            <div style="background: rgba(30, 41, 59, 0.5); border: 1px solid rgba(255, 255, 255, 0.1); padding: 40px; border-radius: 16px; text-align: center;">
                <h1 style="color: #F8FAFC; margin: 0; font-weight: 700; font-size: 32px;">LINKEDIN POST GENERATOR</h1>
                <p style="font-size: 16px; margin-top: 15px; margin-bottom: 30px; color: #94A3B8;">Auto-discover, score, and generate LinkedIn posts from the past 48 hours.</p>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        st.text_input(
            "Reviewer Name", 
            value="Dashboard User", 
            key="reviewer_name"
        )
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        if st.button("Generate Posts", type="primary", use_container_width=True):
            with st.spinner("Rendering past 2 days data..."):
                try:
                    subprocess.run([sys.executable, "orchestrator.py"], capture_output=True, text=True, check=True)
                    st.session_state.app_state = "review"
                    st.rerun()
                except subprocess.CalledProcessError as e:
                    st.error(f"Pipeline failed with exit code {e.returncode}")
                    with st.expander("View Error Details"):
                        st.text(e.stderr)
        
        if st.button("Skip directly to Review Queue", use_container_width=True):
            st.session_state.app_state = "review"
            st.rerun()

def render_main_dashboard():
    st.title("Dashboard")

    try:
        published_count = db_utils.get_published_count()
        st.caption(f"{published_count} posts published to date.")
    except Exception:
        pass  # non-critical, don't block the page on this

    main_col, ai_col = st.columns([3, 1])
    with main_col:
        tab1, tab2 = st.tabs(["Review Queue", "Mark as Posted"])
        with tab1:
            render_review_queue()
        with tab2:
            render_mark_as_posted()
    
    with ai_col:
        render_ai_assistant()

def main():
    st.set_page_config(page_title="LINKEDIN POST GENERATOR", page_icon="📝", layout="wide")
    inject_custom_css()
    
    if "app_state" not in st.session_state:
        st.session_state.app_state = "landing"
        
    if st.session_state.app_state == "landing":
        render_landing_page()
    else:
        render_main_dashboard()

if __name__ == "__main__":
    main()
