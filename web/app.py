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
        font-size: 2.2rem;
        font-weight: 700;
        color: #1E3A8A;
        margin-bottom: 0.2rem;
    }
    .sub-header {
        font-size: 1.05rem;
        color: #475569;
        margin-bottom: 1.5rem;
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
        gap: 12px;
    }
    .stTabs [data-baseweb="tab"] {
        height: 44px;
        font-weight: 600;
        font-size: 0.95rem;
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
        st.info("No API Key Provided: Operating in Algorithmic Fallback Mode (Full Pipeline Enabled)", icon="ℹ️")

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
    '<div class="sub-header">Transforms high-level research questions into publication-grade executive briefings with live web citations, automated chart visualizations, and one-click PDF downloads.</div>',
    unsafe_allow_html=True
)

st.markdown("""
<span class="metric-badge">Autonomous Query Planner</span>
<span class="metric-badge">Live Web Grounding</span>
<span class="metric-badge">Multi-Source Verification</span>
<span class="metric-badge">Quantitative Visual Analytics</span>
<span class="metric-badge">ReportLab PDF Engine</span>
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

    except Exception as e:
        status_container.update(label=f"❌ Execution failed: {str(e)}", state="error")
        st.error(f"Error during execution: {e}")

# -----------------------------------------------------------------------------
# Results Presentation
# -----------------------------------------------------------------------------
if "latest_report" in st.session_state:
    report = st.session_state["latest_report"]

    st.divider()
    st.subheader(f"📑 {report.title}")
    st.caption(f"Topic: **{report.topic}** | Generated at: `{report.generated_at}`")

    tab_report, tab_charts, tab_matrix, tab_sources, tab_export = st.tabs([
        "📄 Executive Briefing",
        "📈 Visual Analytics",
        "📊 Comparative Matrix",
        "📚 Verified Sources",
        "💾 Export & Download"
    ])

    with tab_report:
        st.markdown("### 📌 Executive Summary")
        st.info(report.executive_summary)

        st.markdown("### 💡 Strategic Key Takeaways")
        for bullet in report.key_takeaways:
            st.markdown(f"- {bullet}")

        st.divider()
        for sec in report.sections:
            st.markdown(f"### {sec.heading}")
            st.markdown(sec.content)

    with tab_charts:
        st.markdown("### 📈 Quantitative Visual Analytics")
        if report.charts:
            for chart in report.charts:
                st.markdown(f"#### {chart.title}")
                if chart.filepath and os.path.exists(chart.filepath):
                    st.image(chart.filepath, use_container_width=True)
                else:
                    st.warning("Chart render file unavailable.")
        else:
            st.info("No quantitative chart data identified in this briefing.")

    with tab_matrix:
        st.markdown("### 📊 Comparative Analysis Matrix")
        if report.comparative_table:
            headers = report.comparative_table.get("headers", [])
            rows = report.comparative_table.get("rows", [])
            if headers and rows:
                import pandas as pd
                df = pd.DataFrame(rows, columns=headers)
                st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.info("No comparative matrix table generated for this topic.")

    with tab_sources:
        st.markdown(f"### 📚 Verified Sources & Citations ({len(report.sources)})")
        for src in report.sources:
            with st.expander(f"[{src.index}] {src.title}"):
                st.markdown(f"**URL:** [{src.url}]({src.url})")
                st.markdown(f"**Type:** `{src.source_type.upper()}`")
                st.markdown(f"**Snippet Preview:** *{src.snippet}*")
                if src.content:
                    st.caption("Scraped Content Preview:")
                    st.text(src.content[:600] + ("..." if len(src.content) > 600 else ""))

    with tab_export:
        st.markdown("### 💾 Download & Export Deliverables")
        c_pdf, c_md = st.columns(2)

        with c_pdf:
            if report.pdf_path and os.path.exists(report.pdf_path):
                with open(report.pdf_path, "rb") as f:
                    pdf_bytes = f.read()
                st.download_button(
                    label="📥 Download Executive Briefing (PDF)",
                    data=pdf_bytes,
                    file_name=os.path.basename(report.pdf_path),
                    mime="application/pdf",
                    type="primary",
                    use_container_width=True
                )
                st.caption(f"Saved locally at: `{report.pdf_path}`")
            else:
                st.warning("PDF not available for download.")

        with c_md:
            st.download_button(
                label="📝 Download Markdown Report (.md)",
                data=report.markdown_content,
                file_name=f"research_{report.topic[:20].strip().replace(' ', '_')}.md",
                mime="text/markdown",
                use_container_width=True
            )
