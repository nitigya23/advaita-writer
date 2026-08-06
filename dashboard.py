"""
dashboard.py
------------
Streamlit-based UI for Advaita's LinkedIn content pipeline.
"""

import os
import streamlit as st
import requests
import db_utils
import writer_agent

# ---------------------------------------------------------------------------
# Setup & Styling
# ---------------------------------------------------------------------------
st.set_page_config(page_title="Advaita Content Review Dashboard", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,400..700&family=Inter:wght@400;500;600&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}
h1, [data-testid="stMarkdownContainer"] > h2 {
    font-family: 'Fraunces', serif !important;
}
button[data-baseweb="tab"] {
    font-family: 'Fraunces', serif !important;
}

/* Increase visual weight of card borders */
[data-testid="stVerticalBlockBorderWrapper"] {
    border: 2px solid #E2E1DC !important;
    padding: 1.5rem !important;
    border-radius: 8px !important;
    box-shadow: 0 2px 4px rgba(0,0,0,0.05) !important;
}

/* Custom button scoping by unique wrapper container */
div[data-testid="stMarkdownContainer"]:has(.reject-btn-wrapper) + div.stButton > button {
    background-color: #B4433D !important;
    border-color: #B4433D !important;
    color: white !important;
}

div[data-testid="stMarkdownContainer"]:has(.regen-btn-wrapper) + div.stButton > button {
    background-color: #4A5FBF !important;
    border-color: #4A5FBF !important;
    color: white !important;
}
</style>
""", unsafe_allow_html=True)


def render_status_pill(status: str, text: str) -> str:
    """
    Renders a rounded status pill with Advaita design system colors.
    Used for PASS, REJECTED, PENDING, or AI tags.
    """
    colors = {
        "PASS": "#1B6B5C",
        "REJECTED": "#B4433D",
        "PENDING": "#E2E1DC",
        "AI": "#4A5FBF"
    }
    color = colors.get(status, "#E2E1DC")
    text_color = "#1C1F26" if status == "PENDING" else "white"
    return f'<span style="background-color: {color}; color: {text_color}; padding: 2px 8px; border-radius: 12px; font-size: 12px; font-weight: bold;">{text}</span>'


def render_structured_post(text: str) -> None:
    """
    Parses a post by the 5 known labels and renders them as structured HTML blocks.
    """
    labels = ["Hook:", "Insight:", "Why it matters:", "Advaita perspective:", "CTA:"]
    lines = text.strip().split('\n')
    current_label = None
    current_content = []
    
    html_out = '<div style="background: #FAFAFA; padding: 1.25rem; border-radius: 6px; border: 1px solid #EAEAEA; margin-bottom: 1rem;">'
    
    def flush_section():
        nonlocal html_out, current_label, current_content
        if not current_label and not current_content:
            return
        
        lbl = current_label or "Uncategorized:"
        content_str = "<br>".join(current_content).strip()
        
        html_out += f'''
        <div style="margin-bottom: 1rem;">
            <div style="font-size: 0.75rem; font-weight: 700; color: #1B6B5C; text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: 0.25rem;">
                {lbl.replace(":", "")}
            </div>
            <div style="font-size: 0.95rem; color: #333; line-height: 1.5;">
                {content_str}
            </div>
        </div>
        '''
        current_content.clear()
        
    for line in lines:
        line_stripped = line.strip()
        found_label = False
        for label in labels:
            if line_stripped.startswith(label):
                flush_section()
                current_label = label
                current_content.append(line_stripped[len(label):].strip())
                found_label = True
                break
        
        if not found_label:
            if line_stripped == "" and not current_content:
                continue
            current_content.append(line_stripped)
            
    flush_section()
    html_out += '</div>'
    
    st.markdown(html_out, unsafe_allow_html=True)


def generate_ai_redraft(current_text: str, instruction: str) -> str:
    api_key = os.environ.get("DEEPSEEK_API_KEY")
    if not api_key:
        raise ValueError("DEEPSEEK_API_KEY is missing. Add it to .env.")
        
    url = "https://api.deepseek.com/chat/completions"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}"
    }
    
    user_prompt = f"""\
Here is the current draft of the LinkedIn post:
---
{current_text}
---

INSTRUCTION FOR REVISION: {instruction}

Please revise the post according to the instruction, while strictly maintaining the required 5-part structure and tone.
"""
    
    payload = {
        "model": "deepseek-chat",
        "max_tokens": 600,
        "messages": [
            {"role": "system", "content": writer_agent.get_system_prompt()},
            {"role": "user", "content": user_prompt}
        ]
    }
    
    resp = requests.post(url, headers=headers, json=payload, timeout=30)
    resp.raise_for_status()
    data = resp.json()
    return data["choices"][0]["message"]["content"].strip()


# ---------------------------------------------------------------------------
# UI State & Layout
# ---------------------------------------------------------------------------
if "skipped" not in st.session_state:
    st.session_state["skipped"] = set()

# Fetch pending drafts early so both the sidebar and the main queue can use them
try:
    pending_drafts = db_utils.get_pending_drafts()
except Exception as e:
    st.error(f"Failed to query database: {e}")
    pending_drafts = []

try:
    approved_drafts = db_utils.get_approved_unpublished_drafts()
except Exception as e:
    st.error(f"Failed to query database: {e}")
    approved_drafts = []

try:
    published_count = db_utils.get_published_count()
except Exception as e:
    st.error(f"Failed to query database: {e}")
    published_count = 0

# Filter out skipped drafts for this session
display_drafts = [d for d in pending_drafts if d["draft_id"] not in st.session_state["skipped"]]

# ==========================================
# SIDEBAR: AI Redraft Assistant
# ==========================================
with st.sidebar:
    st.header("Review Settings")
    reviewer_name = st.text_input("Reviewer Name", value="user", key="reviewer_name_input")
    st.divider()
    
    st.header("AI Redraft Assistant")
    
    if not display_drafts:
        st.info("No drafts pending — nothing to redraft.")
    else:
        # Create a mapping for the selectbox
        draft_options = {d["draft_id"]: d for d in display_drafts}
        
        selected_draft_id = st.selectbox(
            "Select Draft",
            options=list(draft_options.keys()),
            format_func=lambda x: draft_options[x]["title"]
        )
        
        st.write("---")
        pillar_opts = ["", "AI News", "Business Use Case", "Case Study", "Founder Insight"]
        selected_pillar = st.selectbox("Content Pillar", options=pillar_opts, index=0)
        
        selected_angle = st.text_input("Angle", placeholder="e.g. focus on cost savings for SMEs")
        selected_tone = st.text_input("Tone", placeholder="e.g. educational, analytical, conversational")
        
        other_instructions = st.text_area("Other instructions (optional)")
        
        st.markdown('<div class="regen-btn-wrapper"></div>', unsafe_allow_html=True)
        if st.button("Regenerate", key="sidebar_regen"):
            instructions = []
            if selected_pillar:
                instructions.append(f"Shift the content pillar to {selected_pillar}.")
            if selected_angle.strip():
                instructions.append(f"Adjust the angle to focus on: {selected_angle.strip()}.")
            if selected_tone.strip():
                instructions.append(f"Use a {selected_tone.strip()} tone.")
            if other_instructions.strip():
                instructions.append(other_instructions.strip())
                
            if not instructions:
                st.warning("Fill in at least one field before regenerating.")
            else:
                final_instruction = " ".join(instructions)
                
                text_key = f"draft_text_{selected_draft_id}"
                ai_key = f"ai_flag_{selected_draft_id}"
                
                # Initialize state if the user hasn't visited the draft's card yet
                if text_key not in st.session_state:
                    st.session_state[text_key] = draft_options[selected_draft_id]["post_text"]
                if ai_key not in st.session_state:
                    st.session_state[ai_key] = False
                
                current_text = st.session_state[text_key]
                
                with st.spinner("Regenerating..."):
                    try:
                        revised = generate_ai_redraft(current_text, final_instruction)
                        st.session_state[text_key] = revised
                        st.session_state[ai_key] = True
                        st.rerun()
                    except Exception as e:
                        st.error(f"API Error: {e}")


st.title("Advaita Content Review Dashboard")

col_m1, col_m2, col_m3 = st.columns(3)
col_m1.metric("Pending Review", len(display_drafts))
col_m2.metric("Approved, Not Yet Posted", len(approved_drafts))
col_m3.metric("Posted", published_count)

st.divider()

tab1, tab2 = st.tabs(["Review Queue", "Mark as Posted"])

# ==========================================
# SECTION 1: Review Queue
# ==========================================
with tab1:

    if not display_drafts:
        st.success("🎉 No drafts pending review! You're all caught up.")
    else:
        st.write(f"**Found {len(display_drafts)} drafts pending review.**")

        for draft in display_drafts:
            d_id = draft["draft_id"]
            title = draft["title"]
            post_text = draft["post_text"]
            version = draft["version"]
            topic_id = draft["topic_id"]
            rel_score = draft.get("relevance_score")
            brand_reasoning = draft.get("brand_reasoning", "N/A")

            with st.container(border=True):
                st.subheader(f"Topic: {title}")
                
                cols = st.columns(2)
                with cols[0]:
                    if rel_score is not None:
                        st.markdown(f"**Relevance Score:** {rel_score:.1f}")
                with cols[1]:
                    pill = render_status_pill("PASS", f"Brand: PASS ({brand_reasoning})")
                    st.markdown(pill, unsafe_allow_html=True)
                
                st.write("") # spacer

                # Initialize text in session state if not present
                text_key = f"draft_text_{d_id}"
                ai_key = f"ai_flag_{d_id}"
                if text_key not in st.session_state:
                    st.session_state[text_key] = post_text
                if ai_key not in st.session_state:
                    st.session_state[ai_key] = False

                if st.session_state[ai_key]:
                    ai_pill = render_status_pill("AI", "AI regenerated")
                    st.markdown(ai_pill, unsafe_allow_html=True)
                    st.write("")

                # Read-only structured preview
                render_structured_post(st.session_state[text_key])
                
                # Editable text area
                new_text = st.text_area(
                    "Edit Post (Plain Text)", 
                    value=st.session_state[text_key], 
                    height=200, 
                    key=f"ta_{d_id}"
                )
                
                # Sync text area back to session state so edits are retained
                st.session_state[text_key] = new_text

                # AI Redrafting
                ai_col1, ai_col2 = st.columns([3, 1], vertical_alignment="bottom")
                with ai_col1:
                    instruction = st.text_input("Instructions for AI re-draft (optional)", key=f"inst_{d_id}")
                with ai_col2:
                    # Apply styling via custom container
                    st.markdown('<div class="regen-btn-wrapper"></div>', unsafe_allow_html=True)
                    if st.button("Regenerate with AI", key=f"btn_regen_{d_id}"):
                        if not instruction.strip():
                            st.warning("Please enter an instruction before regenerating.")
                        else:
                            with st.spinner("Regenerating..."):
                                try:
                                    revised = generate_ai_redraft(st.session_state[text_key], instruction)
                                    st.session_state[text_key] = revised
                                    st.session_state[ai_key] = True
                                    st.rerun()
                                except Exception as e:
                                    st.error(f"API Error: {e}")

                st.divider()

                # Action Buttons
                b1, b2, b3, b4 = st.columns(4)
                
                with b1:
                    if st.button("Approve", type="primary", key=f"btn_approve_{d_id}"):
                        try:
                            db_utils.insert_approval(d_id, status="approved", approved_by=reviewer_name)
                            st.rerun()
                        except Exception as e:
                            st.error(f"DB Error: {e}")

                with b2:
                    reject_reason = st.text_input("Reject reason", key=f"rej_reason_{d_id}", label_visibility="collapsed", placeholder="Reason (Required for Reject)")
                    st.markdown('<div class="reject-btn-wrapper"></div>', unsafe_allow_html=True)
                    if st.button("Reject", key=f"btn_reject_{d_id}"):
                        if not reject_reason.strip():
                            st.warning("Reason is required to reject.")
                        else:
                            try:
                                db_utils.insert_approval(d_id, status="rejected", reason=reject_reason, approved_by=reviewer_name)
                                st.rerun()
                            except Exception as e:
                                st.error(f"DB Error: {e}")

                with b3:
                    if st.button("Edit & Approve", type="secondary", key=f"btn_edit_{d_id}"):
                        current_text = st.session_state[text_key]
                        if current_text.strip() == post_text.strip():
                            # No changes, just approve normally
                            try:
                                db_utils.insert_approval(d_id, status="approved", approved_by=reviewer_name)
                                st.rerun()
                            except Exception as e:
                                st.error(f"DB Error: {e}")
                        else:
                            try:
                                new_v = version + 1
                                new_id = db_utils.insert_draft(
                                    topic_id=topic_id, 
                                    post_text=current_text, 
                                    version=new_v, 
                                    parent_draft_id=d_id
                                )
                                reason_new = f"Edited version of draft {d_id}"
                                db_utils.insert_approval(new_id, status="approved", reason=reason_new, approved_by=reviewer_name)
                                
                                reason_old = f"Edited and replaced by draft {new_id}"
                                db_utils.insert_approval(d_id, status="superseded", reason=reason_old, approved_by=reviewer_name)
                                st.rerun()
                            except Exception as e:
                                st.error(f"DB Error: {e}")

                with b4:
                    if st.button("Skip", type="secondary", key=f"btn_skip_{d_id}"):
                        st.session_state["skipped"].add(d_id)
                        st.rerun()


# ==========================================
# SECTION 2: Mark as Posted
# ==========================================
with tab2:
    try:
        approved_drafts = db_utils.get_approved_unpublished_drafts()
    except Exception as e:
        st.error(f"Failed to query database: {e}")
        approved_drafts = []

    if not approved_drafts:
        st.success("No approved drafts pending publication!")
    else:
        st.write(f"**Found {len(approved_drafts)} drafts ready to be posted.**")

        for draft in approved_drafts:
            d_id = draft["draft_id"]
            title = draft["title"]
            post_text = draft["post_text"]

            with st.container(border=True):
                st.subheader(f"Topic: {title}")
                render_structured_post(post_text)
                
                st.write("")
                post_cols = st.columns([3, 1], vertical_alignment="bottom")
                with post_cols[0]:
                    url_input = st.text_input("LinkedIn URL", key=f"url_{d_id}")
                with post_cols[1]:
                    if st.button("Mark as Posted", type="primary", key=f"btn_post_{d_id}"):
                        if not url_input.strip():
                            st.warning("LinkedIn URL is required.")
                        else:
                            try:
                                db_utils.insert_published_post(d_id, post_text, url_input.strip())
                                st.success("Marked as posted!")
                                st.rerun()
                            except Exception as e:
                                st.error(f"DB Error: {e}")
