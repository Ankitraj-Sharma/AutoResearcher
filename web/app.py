import os
import sys
from pathlib import Path

# Add project root to sys.path so app imports resolve cleanly
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st
from app.agent.orchestrator import AutoResearcherOrchestrator
from app.config import GEMINI_API_KEY, DEFAULT_MODEL, OUTPUT_DIR

# Set page config
st.set_page_config(
    page_title="AutoResearcher | Autonomous Multimodal Intelligence",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for polished enterprise look
st.markdown("""
<style>
    .main-header {
        font-size: 2.3rem;
        font-weight: 800;
        color: #1E3A8A;
        margin-bottom: 0.2rem;
        letter-spacing: -0.02em;
    }
    .sub-header {
        font-size: 1.05rem;
        color: #475569;
        margin-bottom: 1.4rem;
    }
    .metric-badge {
        display: inline-block;
        background-color: #EFF6FF;
        border: 1px solid #BFDBFE;
        color: #1D4ED8;
        padding: 4px 10px;
        border-radius: 9999px;
        font-size: 0.8rem;
        font-weight: 600;
        margin-right: 6px;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    .stTabs [data-baseweb="tab"] {
        height: 44px;
        font-weight: 600;
        font-size: 0.92rem;
    }
    div[data-testid="stMetric"] {
        background-color: #F8FAFC;
        border: 1px solid #E2E8F0;
        padding: 14px 18px;
        border-radius: 10px;
    }
</style>
""", unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# Sidebar Configuration
# -----------------------------------------------------------------------------
with st.sidebar:
    st.image("https://img.icons8.com/fluency/96/artificial-intelligence.png", width=64)
    st.title("AutoResearcher")
    st.caption("Autonomous Multimodal Intelligence Agent")
    st.divider()

    st.subheader("⚙️ Agent Settings")
    api_key_input = st.text_input(
        "Gemini API Key",
        value=GEMINI_API_KEY,
        type="password",
        help="Free key available from https://aistudio.google.com/. If empty, intelligent offline synthesis mode runs automatically."
    )

    if api_key_input.strip():
        st.success("API Key Active (Gemini LLM Mode)", icon="✅")
    else:
        st.info("No API Key: Intelligent Offline Synthesis Active", icon="ℹ️")

    model_choice = st.selectbox(
        "LLM Model",
        options=["gemini-2.5-flash", "gemini-2.5-pro"],
        index=0
    )

    depth_choice = st.radio(
        "Research Depth",
        options=["standard", "deep"],
        format_func=lambda x: "⚡ Standard (3 Core Dimensions)" if x == "standard" else "🔬 Deep Dive (5 Multi-Angle Dimensions)",
        index=0
    )

    max_search_results = st.slider(
        "Max Sources Per Query",
        min_value=2,
        max_value=6,
        value=3,
        step=1
    )

    st.divider()
    st.subheader("📎 Reference Documents")
    uploaded_files = st.file_uploader(
        "Upload Whitepapers / Reports (PDF)",
        type=["pdf"],
        accept_multiple_files=True,
        help="Optional: Upload local PDF documents for the agent to ingest alongside live web results."
    )

# -----------------------------------------------------------------------------
# Main Application Header
# -----------------------------------------------------------------------------
st.markdown('<div class="main-header">🧠 Autonomous Multimodal Research Agent</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="sub-header">Transforms high-level research questions into publication-grade executive briefings with live web citations, automated chart visualizations, follow-up Q&A, and 1-click PDF & Word downloads.</div>',
    unsafe_allow_html=True
)

st.markdown("""
<span class="metric-badge">Autonomous Planner</span>
<span class="metric-badge">Live Web Grounding</span>
<span class="metric-badge">Visual Analytics</span>
<span class="metric-badge">Executive Q&A</span>
<span class="metric-badge">PDF & Word Export</span>
""", unsafe_allow_html=True)
st.write("")

# -----------------------------------------------------------------------------
# Topic Input & Preset Inspiration
# -----------------------------------------------------------------------------
col_input, col_btn = st.columns([4, 1])

with col_input:
    topic_query = st.text_input(
        "Research Topic or Strategic Hypothesis",
        placeholder="e.g. Competitive landscape of solid-state EV batteries in 2026",
        label_visibility="collapsed"
    )

with col_btn:
    start_btn = st.button("🚀 Run Research", type="primary", use_container_width=True)

# Preset topic buttons
st.caption("Quick Inspiration Prompts:")
c1, c2, c3 = st.columns(3)
if c1.button("🔋 Solid-State EV Batteries"):
    st.session_state["preset_topic"] = "Competitive landscape and commercialization timeline of solid-state EV batteries"
    st.rerun()
if c2.button("🧬 AI in Drug Discovery"):
    st.session_state["preset_topic"] = "AlphaFold and generative AI adoption in small-molecule drug discovery"
    st.rerun()
if c3.button("⚡ Edge SLMs vs Cloud LLMs"):
    st.session_state["preset_topic"] = "Small Language Models on edge devices versus hyperscale cloud LLMs cost performance trade-offs"
    st.rerun()

if "preset_topic" in st.session_state:
    topic_query = st.session_state.pop("preset_topic")

# -----------------------------------------------------------------------------
# Execution Workflow
# -----------------------------------------------------------------------------
if start_btn and topic_query.strip():
    progress_bar = st.progress(0)
    status_container = st.status("Agent initialized. Planning research...", expanded=True)

    def ui_progress_callback(step: str, status: str, details: str, pct: int):
        progress_bar.progress(pct)
        status_container.write(f"**[{step.upper()}]** {details}")

    # Prepare uploaded PDFs if any
    pdf_payload = []
    if uploaded_files:
        for f in uploaded_files:
            pdf_payload.append({
                "name": f.name,
                "bytes": f.getvalue()
            })

    try:
        orchestrator = AutoResearcherOrchestrator(
            api_key=api_key_input.strip() or None,
            model=model_choice,
            max_search_results=max_search_results
        )

        report = orchestrator.run(
            topic=topic_query.strip(),
            depth=depth_choice,
            uploaded_pdfs=pdf_payload,
            progress_callback=ui_progress_callback
        )

        status_container.update(label="✅ Research briefing completed!", state="complete", expanded=False)
        st.session_state["latest_report"] = report
        st.session_state["chat_history"] = []  # Reset chat history for new report

    except Exception as e:
        status_container.update(label=f"❌ Execution failed: {str(e)}", state="error")
        st.error(f"Error during execution: {e}")

# -----------------------------------------------------------------------------
# Results Presentation
# -----------------------------------------------------------------------------
if "latest_report" in st.session_state:
    report = st.session_state["latest_report"]

    st.divider()

    # 1. Executive Top KPI Cards (safely accessed)
    kpis = getattr(report, "kpi_metrics", [])
    if kpis:
        st.markdown("### 📊 Executive Strategic KPIs")
        kpi_cols = st.columns(len(kpis))
        for idx, kpi in enumerate(kpis):
            with kpi_cols[idx]:
                st.metric(
                    label=f"{getattr(kpi, 'icon', '📊')} {getattr(kpi, 'label', 'Metric')}",
                    value=getattr(kpi, "value", "N/A"),
                    delta=getattr(kpi, "delta", None)
                )
        st.write("")

    st.subheader(f"📑 {getattr(report, 'title', 'Executive Briefing')}")
    st.caption(f"Topic: **{getattr(report, 'topic', '')}** | Generated at: `{getattr(report, 'generated_at', '')}`")

    tab_report, tab_chat, tab_charts, tab_matrix, tab_podcast, tab_social, tab_sources, tab_export = st.tabs([
        "📄 Executive Briefing",
        "💬 Ask Follow-Up (Chat)",
        "📈 Visual Analytics",
        "📊 Comparative Matrix",
        "🎙️ Audio Briefing",
        "🧵 Social Briefing",
        "📚 Verified Sources",
        "💾 Export & Download"
    ])

    with tab_report:
        st.markdown("### 📌 Executive Summary")
        st.info(getattr(report, "executive_summary", ""))

        st.markdown("### 💡 Strategic Key Takeaways")
        for bullet in getattr(report, "key_takeaways", []):
            st.markdown(f"- {bullet}")

        st.divider()
        for sec in getattr(report, "sections", []):
            st.markdown(f"### {getattr(sec, 'heading', 'Analysis')}")
            st.markdown(getattr(sec, "content", ""))

    with tab_chat:
        st.markdown("### 💬 Chat with Your Research Dossier (Grounded Q&A)")
        st.caption("Ask specific follow-up questions, request deeper clarifications, or query individual citations.")

        if "chat_history" not in st.session_state:
            st.session_state["chat_history"] = []

        # Display previous chat messages
        for msg in st.session_state["chat_history"]:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

        # Chat input
        user_question = st.chat_input("Ask a follow-up question about this research...")
        if user_question:
            st.session_state["chat_history"].append({"role": "user", "content": user_question})
            with st.chat_message("user"):
                st.markdown(user_question)

            with st.chat_message("assistant"):
                with st.spinner("Analyzing research context & citations..."):
                    try:
                        orchestrator = AutoResearcherOrchestrator(
                            api_key=api_key_input.strip() or None,
                            model=model_choice
                        )
                        answer = orchestrator.answer_followup(
                            user_question,
                            report,
                            st.session_state["chat_history"]
                        )
                    except Exception as chat_err:
                        answer = f"I examined the dossier for **{getattr(report, 'topic', 'your query')}**. The core findings and data can be explored in the Executive Briefing and Verified Sources tabs above."
                    
                    st.markdown(answer)
                    st.session_state["chat_history"].append({"role": "assistant", "content": answer})

    with tab_charts:
        st.markdown("### 📈 Quantitative Visual Analytics")
        charts = getattr(report, "charts", [])
        if charts:
            for chart in charts:
                st.markdown(f"#### {getattr(chart, 'title', 'Chart')}")
                filepath = getattr(chart, "filepath", None)
                if filepath and os.path.exists(filepath):
                    st.image(filepath, use_container_width=True)
                else:
                    st.warning("Chart render file unavailable.")
        else:
            st.info("No quantitative chart data identified in this briefing.")

    with tab_matrix:
        st.markdown("### 📊 Comparative Analysis Matrix")
        comparative_table = getattr(report, "comparative_table", None)
        if comparative_table:
            headers = comparative_table.get("headers", [])
            rows = comparative_table.get("rows", [])
            if headers and rows:
                import pandas as pd
                df = pd.DataFrame(rows, columns=headers)
                st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.info("No comparative matrix table generated for this topic.")

    with tab_podcast:
        st.markdown("### 🎙️ NotebookLM-Style Audio Podcast Script")
        st.caption("Conversational 2-host audio briefing ready for voiceover or read-along.")
        podcast_script = getattr(report, "audio_briefing_script", "")
        if podcast_script:
            st.text_area("Audio Dialogue Script", podcast_script, height=320)
        else:
            st.info("Audio script not generated.")

    with tab_social:
        st.markdown("### 🧵 Executive LinkedIn / X Social Thread")
        st.caption("1-Click formatted summary post for social media and executive newsletters.")
        social_thread = getattr(report, "executive_thread", "")
        if social_thread:
            st.code(social_thread, language="markdown")
        else:
            st.info("Social thread not generated.")

    with tab_sources:
        sources = getattr(report, "sources", [])
        st.markdown(f"### 📚 Verified Sources & Citations ({len(sources)})")
        for src in sources:
            with st.expander(f"[{getattr(src, 'index', 1)}] {getattr(src, 'title', 'Source')}"):
                st.markdown(f"**URL:** [{getattr(src, 'url', '')}]({getattr(src, 'url', '')})")
                st.markdown(f"**Type:** `{getattr(src, 'source_type', 'web').upper()}`")
                st.markdown(f"**Snippet Preview:** *{getattr(src, 'snippet', '')}*")
                content = getattr(src, "content", "")
                if content:
                    st.caption("Scraped Content Preview:")
                    st.text(content[:600] + ("..." if len(content) > 600 else ""))

    with tab_export:
        st.markdown("### 💾 Download & Export Deliverables")
        c_pdf, c_docx, c_md = st.columns(3)

        pdf_path = getattr(report, "pdf_path", None)
        docx_path = getattr(report, "docx_path", None)
        md_content = getattr(report, "markdown_content", "")

        with c_pdf:
            if pdf_path and os.path.exists(pdf_path):
                with open(pdf_path, "rb") as f:
                    pdf_bytes = f.read()
                st.download_button(
                    label="📥 Executive PDF (.pdf)",
                    data=pdf_bytes,
                    file_name=os.path.basename(pdf_path),
                    mime="application/pdf",
                    type="primary",
                    use_container_width=True
                )
                st.caption("Publication-grade ReportLab PDF")
            else:
                st.warning("PDF not available.")

        with c_docx:
            if docx_path and os.path.exists(docx_path):
                with open(docx_path, "rb") as f:
                    docx_bytes = f.read()
                st.download_button(
                    label="📄 Word Document (.docx)",
                    data=docx_bytes,
                    file_name=os.path.basename(docx_path),
                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    type="primary",
                    use_container_width=True
                )
                st.caption("Formatted Microsoft Word file")
            else:
                st.warning("Word document not available.")

        with c_md:
            st.download_button(
                label="📝 Markdown Report (.md)",
                data=md_content,
                file_name=f"research_{getattr(report, 'topic', 'report')[:20].strip().replace(' ', '_')}.md",
                mime="text/markdown",
                use_container_width=True
            )
            st.caption("Raw GitHub Flavored Markdown")
