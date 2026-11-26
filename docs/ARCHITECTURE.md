# AutoResearcher: In-Depth Architecture & Design Guide

## 1. Overview
The **Autonomous Multimodal Research & Report Agent** is engineered as an autonomous agentic system capable of deep-dive internet research, multi-document synthesis, quantitative extraction, visual analytics generation, and publication-ready report authoring.

---

## 2. Agentic Workflow Cycle

The system operates across six coordinated states:

1. **State: DECOMPOSITION (Planner)**
   - Takes topic `T` and optional user instructions/depth.
   - Decomposes `T` into $K$ orthogonal search vectors ($K \in [3, 6]$).
   - Identifies candidate numerical metrics for quantitative analysis.

2. **State: INFORMATION GATHERING (Search & Ingestion)**
   - Executes search queries concurrently or sequentially across DuckDuckGo Search.
   - Collects top-ranking web pages, filtering out SEO spam and junk.
   - Scrapes deep content using `BeautifulSoup4` with fallback extractors.
   - Parses any user-uploaded PDF whitepapers using `pypdf`.
   - Compiles a deduplicated, citation-indexed knowledge base ($Source_1, Source_2, \dots, Source_N$).

3. **State: SYNTHESIS & REASONING (Synthesizer)**
   - Analyzes findings across multiple dimensions:
     - Executive Overview & Strategic Relevance
     - Deep Dive Analysis with cross-source corroboration
     - Structured Comparative Matrix (Markdown Table)
     - Market Metrics & Quantitative Data
     - Forward-looking Predictions & Risks
   - Enforces strict in-text citation keys: `[1]`, `[2]`, etc., pointing to the verified knowledge base.

4. **State: QUANTITATIVE VISUALIZATION (Chart Engine)**
   - Inspects the synthesized data for metrics (market projections, adoption curves, benchmark rankings, efficiency metrics).
   - Employs `matplotlib` to render clean, publication-quality graphics.
   - Saves figures as standalone assets and creates embeddable tokens.

5. **State: EXPORT & REPORTING (PDF & Markdown Compiler)**
   - Renders interactive GitHub-flavored Markdown.
   - Compiles a corporate-style multi-page PDF document via `reportlab` with title banner, structured sections, styled tables, embedded charts, and clickable source links.

6. **State: INTERACTION & STREAMING (Web Interface)**
   - Built on `streamlit`.
   - Emits real-time step notifications, thought trajectories, and execution timing.
   - Provides live artifact downloads (`.pdf`, `.md`, charts).

---

## 3. Data Schema Specifications

All internal agent states adhere to strict Pydantic schemas:
- `SourceDocument`: Unique index, title, URL, raw snippet, cleaned full text.
- `SubQueryPlan`: Query string, rationale, expected metrics.
- `ResearchPlan`: Original topic, list of sub-queries, search strategy.
- `ChartSpec`: Chart type, title, labels, values, output path.
- `ResearchReport`: Title, executive summary, sections, comparative table, charts, references, generation timestamp.

---

## 4. Resilience & Error Handling
- **No-API-Key Graceful Fallback:** If no Gemini API key is configured, an intelligent heuristic synthesis engine executes the search, extracts real web results, builds the citation matrix, generates charts, and compiles the PDF so the application always delivers value.
- **Search Failures:** Automatically falls back to secondary queries and sanitizes queries if search engines return rate limits.
- **Web Scraping Timeouts:** Hard timeout of 8 seconds per URL to prevent hanging threads.
- **ReportLab Formatting:** Automatic pagination and table cell wrapping to avoid PDF overflows.
