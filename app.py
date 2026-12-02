import os
import sys
import re
from datetime import datetime

# ── Path setup ────────────────────────────────────────────────────────────────
ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
SRC_DIR  = os.path.join(ROOT_DIR, "src", "ai-research-assistant")

for p in [ROOT_DIR, SRC_DIR]:
    if p not in sys.path:
        sys.path.insert(0, p)

import streamlit as st
from pipelines.pipeline import run_research_pipeline

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="ResearchAI",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
.stApp { background-color: #0B1020; color: #E5E7EB; }
[data-testid="stHeader"] { background: rgba(11,16,32,0.95); }
[data-testid="stSidebar"] { background-color: #10182B; border-right: 1px solid #27344D; }
.block-container { padding-top: 2rem; max-width: 1400px; }

.hero-title { font-size: 34px; font-weight: 800; color: #F8FAFC; letter-spacing: -1px; margin-bottom: 4px; }
.hero-title span { color: #9B7BFF; }
.hero-sub { color: #64748B; font-size: 14px; margin-bottom: 24px; }
.section-title { color: #F8FAFC; font-size: 18px; font-weight: 700; margin: 24px 0 12px; }

.agent-card {
    background: #151F33; border: 1px solid #293750;
    border-radius: 12px; padding: 18px; min-height: 120px;
}
.agent-icon { font-size: 26px; }
.agent-name { color: #F8FAFC; font-size: 15px; font-weight: 700; margin-top: 8px; }
.agent-desc { color: #94A3B8; font-size: 12px; margin-top: 4px; }

.stButton > button { border-radius: 8px; min-height: 42px; font-weight: 600; border: 1px solid #344563; }
.stTextArea textarea { background: #151F33 !important; color: #F8FAFC !important; border: 1px solid #344563 !important; border-radius: 10px !important; }
.stTabs [data-baseweb="tab-list"] { background: #111A2D; border-radius: 10px; gap: 8px; }
.stTabs [data-baseweb="tab"] { color: #CBD5E1; }
.stTabs [aria-selected="true"] { color: #A78BFA !important; }
hr { border-color: #27344D; }
.footer { color: #475569; text-align: center; padding: 28px 0 8px; font-size: 12px; }
</style>
""", unsafe_allow_html=True)

# ── Session state ─────────────────────────────────────────────────────────────
for key, val in {
    "research_data": None,
    "research_topic": "",
    "research_history": [],
    "page": "Dashboard",
}.items():
    if key not in st.session_state:
        st.session_state[key] = val

# ── Helpers ───────────────────────────────────────────────────────────────────
def get_score(feedback):
    m = re.search(r"Score:\s*(\d+(?:\.\d+)?)\s*/\s*10", str(feedback), re.IGNORECASE)
    return float(m.group(1)) if m else None

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="text-align:center;padding:16px 0 8px;">
        <div style="font-size:38px;">🔬</div>
        <h2 style="color:#F8FAFC;margin:6px 0 2px;">ResearchAI</h2>
        <p style="color:#64748B;font-size:12px;margin:0;">Intelligent Research Workspace</p>
    </div>
    """, unsafe_allow_html=True)

    st.divider()
    st.markdown("**WORKSPACE**")
    st.radio("nav", ["Dashboard", "Research Results", "Research History"],
             key="page", label_visibility="collapsed")

    st.divider()
    st.markdown("**DISPLAY SETTINGS**")
    show_search = st.toggle("Show Search Results", value=True)
    show_reader = st.toggle("Show Scraped Content", value=True)
    show_critic = st.toggle("Show Critic Feedback", value=True)

    st.divider()
    st.markdown("**AI CONFIGURATION**")
    st.caption("🧠 Model: NVIDIA Nemotron")
    st.caption("⚡ Provider: OpenRouter")
    st.caption("🔗 Framework: LangChain")
    st.divider()
    st.caption("ResearchAI v1.0")

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown('<div class="hero-title">AI Research <span>Assistant</span></div>', unsafe_allow_html=True)
st.markdown('<div class="hero-sub">Powered by a 4-agent AI pipeline — search, read, write, critique.</div>', unsafe_allow_html=True)

# ── Dashboard ─────────────────────────────────────────────────────────────────
if st.session_state.page == "Dashboard":

    st.markdown('<div class="section-title">Your AI Research Team</div>', unsafe_allow_html=True)

    cols = st.columns(4)
    agents = [
        ("🔍", "Search Agent",  "Finds relevant web sources via Tavily"),
        ("📖", "Reader Agent",  "Scrapes & extracts page content"),
        ("✍️", "Writer Chain",  "Drafts a structured research report"),
        ("🧠", "Critic Chain",  "Scores and reviews the report"),
    ]
    for col, (icon, name, desc) in zip(cols, agents):
        with col:
            st.markdown(f"""
            <div class="agent-card">
                <div class="agent-icon">{icon}</div>
                <div class="agent-name">{name}</div>
                <div class="agent-desc">{desc}</div>
            </div>""", unsafe_allow_html=True)

    st.markdown('<div class="section-title">🚀 Start New Research</div>', unsafe_allow_html=True)

    with st.container(border=True):
        topic = st.text_area(
            "What would you like to research?",
            placeholder="e.g. The impact of AI on the global job market in 2026...",
            height=100,
            key="topic_input",
        )
        st.caption("Your four AI agents will collaborate to produce a detailed, cited report.")
        start = st.button("🚀 Start Research", type="primary", use_container_width=True)

    if start:
        if not topic.strip():
            st.warning("Please enter a research topic.")
        else:
            st.markdown('<div class="section-title">⚙️ Agent Execution</div>', unsafe_allow_html=True)

            progress  = st.progress(0)
            status    = st.empty()
            stages    = [
                ("🔍", "Search Agent"),
                ("📖", "Reader Agent"),
                ("✍️", "Writer Chain"),
                ("🧠", "Critic Chain"),
            ]

            stage_display = st.empty()

            def update_progress(step, message):
                progress.progress(min(step * 25, 100))
                status.info(f"**Step {step}/4** — {message}")
                lines = []
                for i, (icon, name) in enumerate(stages):
                    if i + 1 < step:
                        lines.append(f"✅ {icon} **{name}** — Completed")
                    elif i + 1 == step:
                        lines.append(f"🔄 {icon} **{name}** — Running...")
                    else:
                        lines.append(f"⏳ {icon} **{name}** — Waiting")
                stage_display.markdown("\n\n".join(lines))

            try:
                with st.spinner("AI agents are working on your research..."):
                    result = run_research_pipeline(topic, progress_callback=update_progress)

                st.session_state.research_data  = result
                st.session_state.research_topic = topic
                st.session_state.research_history.insert(0, {
                    "topic": topic,
                    "date":  datetime.now().strftime("%d %b %Y, %I:%M %p"),
                    "data":  result,
                })

                progress.progress(100)
                status.success("✅ All agents completed successfully!")
                stage_display.markdown("\n\n".join(
                    [f"✅ {icon} **{name}** — Completed" for icon, name in stages]
                ))
                st.success("Your research report is ready! Open **Research Results** in the sidebar.")
                st.balloons()

            except Exception as e:
                status.error("Pipeline failed.")
                st.exception(e)

    st.markdown('<div class="section-title">📚 Recent Research</div>', unsafe_allow_html=True)
    if st.session_state.research_history:
        for item in st.session_state.research_history[:3]:
            with st.expander(f"📄 {item['topic']} — {item['date']}"):
                st.write(str(item["data"]["report"])[:500] + "...")
    else:
        st.info("No research yet. Start one above!")

# ── Research Results ──────────────────────────────────────────────────────────
elif st.session_state.page == "Research Results":

    data = st.session_state.research_data

    if data is None:
        st.info("No research available yet. Go to **Dashboard** to start one.")
    else:
        st.markdown(f"## 📊 Research Results")
        st.markdown(f"**Topic:** {st.session_state.research_topic}")

        tab1, tab2, tab3, tab4 = st.tabs([
            "🔍 Search Results", "📖 Scraped Content",
            "📝 Final Report",   "🧠 Critic Review",
        ])

        with tab1:
            st.markdown("### Search Agent Output")
            if show_search:
                st.markdown(data["search_results"])
            else:
                st.info("Hidden — toggle in sidebar.")

        with tab2:
            st.markdown("### Reader Agent Output")
            if show_reader:
                st.markdown(data["scraped_content"])
            else:
                st.info("Hidden — toggle in sidebar.")

        with tab3:
            st.markdown("### Research Report")
            report = str(data["report"])
            st.markdown(report)
            st.divider()
            c1, c2 = st.columns(2)
            with c1:
                st.download_button("⬇️ Download Markdown", data=report,
                                   file_name="research_report.md", mime="text/markdown",
                                   use_container_width=True)
            with c2:
                st.download_button("⬇️ Download TXT", data=report,
                                   file_name="research_report.txt", mime="text/plain",
                                   use_container_width=True)

        with tab4:
            st.markdown("### Critic Evaluation")
            if show_critic:
                feedback = str(data["feedback"])
                score = get_score(feedback)
                if score is not None:
                    st.metric("Quality Score", f"{score} / 10")
                st.markdown(feedback)
            else:
                st.info("Hidden — toggle in sidebar.")

# ── Research History ──────────────────────────────────────────────────────────
elif st.session_state.page == "Research History":

    st.markdown("## 📚 Research History")
    history = st.session_state.research_history

    if not history:
        st.info("No previous research found.")
    else:
        for i, item in enumerate(history):
            with st.expander(f"📄 {item['topic']} — {item['date']}"):
                st.markdown(str(item["data"]["report"]))
                c1, c2 = st.columns(2)
                with c1:
                    st.download_button("⬇️ Download", data=str(item["data"]["report"]),
                                       file_name=f"report_{i+1}.md", mime="text/markdown",
                                       key=f"dl_{i}", use_container_width=True)
                with c2:
                    if st.button("Load into Results", key=f"load_{i}", use_container_width=True):
                        st.session_state.research_data  = item["data"]
                        st.session_state.research_topic = item["topic"]
                        st.session_state.page = "Research Results"
                        st.rerun()

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="footer">
    ResearchAI v1.0 &nbsp;·&nbsp; LangChain · OpenRouter · Streamlit
</div>
""", unsafe_allow_html=True)
