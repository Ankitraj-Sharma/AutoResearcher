import os
import json
import logging
from typing import List, Optional, Callable, Dict, Any

from app.models import (
    ResearchPlan,
    SourceDocument,
    ResearchReport,
    ChartData
)
from app.config import (
    GEMINI_API_KEY,
    DEFAULT_MODEL,
    OUTPUT_DIR,
    MAX_SEARCH_RESULTS_PER_QUERY
)
from app.agent.planner import ResearchPlanner
from app.agent.synthesizer import ResearchSynthesizer
from app.tools.search_tool import WebSearchTool
from app.tools.scraper import ContentScraper
from app.tools.pdf_tool import PDFExtractorTool
from app.tools.chart_generator import VisualAnalyticsGenerator
from app.reporter.pdf_exporter import PDFReportExporter
from app.reporter.docx_exporter import DOCXReportExporter

logger = logging.getLogger(__name__)

ProgressCallback = Callable[[str, str, str, int], None]

class AutoResearcherOrchestrator:
    def __init__(
        self,
        api_key: Optional[str] = None,
        model: str = DEFAULT_MODEL,
        max_search_results: int = MAX_SEARCH_RESULTS_PER_QUERY
    ):
        self.api_key = api_key or GEMINI_API_KEY
        self.model = model
        self.max_search_results = max_search_results

        self.planner = ResearchPlanner(api_key=self.api_key, model=self.model)
        self.search_tool = WebSearchTool(max_results=self.max_search_results)
        self.scraper = ContentScraper()
        self.chart_gen = VisualAnalyticsGenerator()
        self.synthesizer = ResearchSynthesizer(api_key=self.api_key, model=self.model)
        self.pdf_exporter = PDFReportExporter()
        self.docx_exporter = DOCXReportExporter()

    def run(
        self,
        topic: str,
        depth: str = "standard",
        uploaded_pdfs: Optional[List[Dict[str, Any]]] = None,
        progress_callback: Optional[ProgressCallback] = None
    ) -> ResearchReport:
        """
        Executes the full end-to-end autonomous research loop.
        """
        def update_progress(step: str, status: str, details: str, pct: int):
            if progress_callback:
                progress_callback(step, status, details, pct)

        # -------------------------------------------------------------
        # Step 1: Deconstruction & Research Planning
        # -------------------------------------------------------------
        update_progress("Planning", "running", f"Deconstructing topic '{topic}' into orthogonal research vectors...", 10)
        plan: ResearchPlan = self.planner.create_plan(topic, depth=depth)
        update_progress("Planning", "completed", f"Formulated {len(plan.sub_queries)} strategic search vectors.", 20)

        # -------------------------------------------------------------
        # Step 2: Ingest Uploaded Documents (if any)
        # -------------------------------------------------------------
        sources: List[SourceDocument] = []
        source_counter = 1

        if uploaded_pdfs:
            update_progress("Ingestion", "running", f"Parsing {len(uploaded_pdfs)} provided reference documents...", 25)
            for pdf_item in uploaded_pdfs:
                filename = pdf_item.get("name", "Document.pdf")
                file_bytes = pdf_item.get("bytes")
                if file_bytes:
                    extracted_text = PDFExtractorTool.extract_from_bytes(file_bytes, filename=filename)
                    if extracted_text.strip():
                        sources.append(
                            SourceDocument(
                                index=source_counter,
                                title=f"[Uploaded PDF] {filename}",
                                url=f"file://{filename}",
                                snippet=extracted_text[:250].replace("\n", " "),
                                content=extracted_text,
                                source_type="pdf"
                            )
                        )
                        source_counter += 1

        # -------------------------------------------------------------
        # Step 3: Multi-Source Web Search
        # -------------------------------------------------------------
        update_progress("Searching", "running", "Querying live web engines across planned dimensions...", 35)
        seen_urls = set(s.url for s in sources)

        for sq in plan.sub_queries:
            results = self.search_tool.search(sq.query, max_results=self.max_search_results)
            for item in results:
                url = item["url"]
                if url not in seen_urls:
                    seen_urls.add(url)
                    sources.append(
                        SourceDocument(
                            index=source_counter,
                            title=item["title"],
                            url=url,
                            snippet=item["snippet"],
                            content="",
                            source_type="web"
                        )
                    )
                    source_counter += 1

        update_progress("Searching", "completed", f"Discovered {len(sources)} candidate sources across web and uploads.", 50)

        # -------------------------------------------------------------
        # Step 4: Web Content Scraping & Deep Sanitization
        # -------------------------------------------------------------
        update_progress("Scraping", "running", "Scraping full text articles from verified web sources...", 60)
        web_sources = [s for s in sources if s.source_type == "web"]
        # Scrape top 6 web sources to keep latency and payload optimal
        for src in web_sources[:6]:
            content = self.scraper.scrape(src.url)
            if content:
                src.content = content

        update_progress("Scraping", "completed", "Evidence corpus compiled and sanitized.", 70)

        # -------------------------------------------------------------
        # Step 5: Synthesis, Citation Grounding, Audio & Social Briefing
        # -------------------------------------------------------------
        update_progress("Synthesis", "running", "Synthesizing executive briefing, KPI metrics, and podcast script...", 80)
        report: ResearchReport = self.synthesizer.synthesize(topic, sources)

        # -------------------------------------------------------------
        # Step 6: Visual Analytics & Chart Generation
        # -------------------------------------------------------------
        update_progress("Visualization", "running", "Generating quantitative visual analytics charts...", 88)
        for chart in report.charts:
            self.chart_gen.render_chart(chart)

        # Re-render markdown to include chart links
        report.markdown_content = self.synthesizer.render_markdown(report)

        # -------------------------------------------------------------
        # Step 7: Publishing & Document Compilation (PDF & DOCX)
        # -------------------------------------------------------------
        update_progress("Exporting", "running", "Compiling publication-ready PDF & Word deliverables...", 94)
        pdf_path = self.pdf_exporter.export(report)
        report.pdf_path = pdf_path

        docx_path = self.docx_exporter.export(report)
        report.docx_path = docx_path

        # Save markdown and JSON artifacts
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        safe_topic = "".join(c for c in topic if c.isalnum() or c in (" ", "_")).rstrip().replace(" ", "_").lower()
        md_file = OUTPUT_DIR / f"report_{safe_topic}.md"
        with open(md_file, "w", encoding="utf-8") as f:
            f.write(report.markdown_content)

        update_progress("Complete", "completed", "Research Briefing, Visual Analytics, and Exports ready!", 100)
        return report

    def answer_followup(
        self,
        question: str,
        report: ResearchReport,
        chat_history: Optional[List[Dict[str, str]]] = None
    ) -> str:
        """Answer follow-up questions grounded in the research report."""
        return self.synthesizer.answer_followup(question, report, chat_history)
