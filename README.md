# 🧠 AutoResearcher: Autonomous Multimodal Research & Report Agent

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://autoresearcherone.streamlit.app/)
[![GitHub Repo](https://img.shields.io/badge/GitHub-Repository-blue?logo=github)](https://github.com/Ankitraj-Sharma/AutoResearcher)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

> **🚀 Live Web Application:** [autoresearcherone.streamlit.app](https://autoresearcherone.streamlit.app/)

An autonomous research intelligence system that transforms high-level topics into verified executive research briefings with web citations, quantitative chart visualizations, and publication-ready PDF exports.

---

## 🌟 Key Highlights
- **Autonomous Query Planning:** Decomposes complex topics into targeted multi-angle sub-queries.
- **Multimodal Evidence Ingestion:** Crawls live web search results (DuckDuckGo Search) and extracts full-text sections, with support for local PDF uploads.
- **Strict Evidence Grounding:** All assertions in the briefing are tethered to numbered source citations (`[1]`, `[2]`, etc.).
- **Automatic Quantitative Visualizations:** Discovers numerical comparisons in research and plots high-resolution charts.
- **Multi-Format Export:** Generates formatted Markdown, raw JSON artifacts, and polished PDF briefings via ReportLab.
- **Real-Time Interactive UI:** Streamlit interface displaying real-time agent thoughts, step timelines, citation explorers, and one-click PDF downloads.

---

## 🏗️ System Architecture

```
User Query / Topic
       │
       ▼
[Planner Agent] ────────► Sub-Queries & Hypothesis Breakdown
       │
       ▼
[Search & Scraper Tools] ─► Live Web Search (DDGS) + Content Sanitization + PDF Ingestion
       │
       ▼
[Knowledge Aggregator] ──► Source Indexing & Verification Corpus
       │
       ▼
[Synthesizer Agent] ─────► Deep Analysis, Structured Tables, Citation Linking [1], [2]
       │
       ├──► [Chart Generator] ──► Numerical extraction & Matplotlib plots
       │
       ▼
[Reporter & Exporter] ───► Executive Briefing PDF (ReportLab) + Markdown
       │
       ▼
[Streamlit Dashboard] ───► Real-time execution log, interactive tabs & downloads
```

---

## 🚀 Quick Start Guide

### 1. Requirements
Python 3.10+ (Tested on Python 3.14).

### 2. Environment Setup
```bash
# Navigate to the project directory
cd research_agent

# (Optional) Set your Gemini API Key in .env or provide it directly in the Web UI
cp .env.example .env
```

Add your Gemini API key inside `.env`:
```env
GEMINI_API_KEY="your-gemini-api-key-here"
```
*(Note: If you do not have an API key right now, the agent includes an intelligent offline synthesis fallback so you can test the entire pipeline immediately!)*

### 3. Launch the Application
```bash
streamlit run web/app.py
```

Open your browser at `http://localhost:8501`.

---

## 📂 Project Structure

```
research_agent/
├── app/
│   ├── agent/
│   │   ├── orchestrator.py      # Main pipeline controller
│   │   ├── planner.py           # Sub-query decomposition & strategy
│   │   └── synthesizer.py       # LLM synthesis & citation grounding
│   ├── tools/
│   │   ├── search_tool.py       # DuckDuckGo web search
│   │   ├── scraper.py           # Web content scraping & sanitizing
│   │   ├── pdf_tool.py          # PDF document reader
│   │   └── chart_generator.py   # Automated quantitative charting
│   ├── reporter/
│   │   └── pdf_exporter.py      # ReportLab PDF generator
│   ├── config.py                # System settings
│   └── models.py                # Pydantic schemas
├── web/
│   └── app.py                   # Streamlit web application
├── docs/
│   └── ARCHITECTURE.md          # Full architectural blueprint
├── tests/
│   └── test_pipeline.py         # Automated pipeline smoke test
├── requirements.txt             # Project dependencies
└── README.md                    # This file
```

---

## 📜 License
MIT License. Created for high-impact AI/ML portfolios and production intelligence pipelines.
