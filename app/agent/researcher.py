import re
import logging
from pathlib import Path
from typing import Callable, Optional
from datetime import datetime

from app.config import Config
from app.agent.state import ResearchState, Citation
from app.agent.planner import QueryPlanner
from app.tools.search import SearchEngine
from app.tools.scraper import ContentScraper
from app.tools.visualizer import ChartGenerator
from app.agent.synthesizer import ReportSynthesizer
from app.reporter.compiler import ReportCompiler

logger = logging.getLogger(__name__)

class AutonomousResearcher:
    """Master Agentic Workflow Orchestrator for Multimodal Research."""

    def __init__(self, output_root: Optional[Path] = None):
        self.output_root = output_root or Config.OUTPUTS_DIR
        self.planner = QueryPlanner()
        self.search_engine = SearchEngine()
        self.scraper = ContentScraper()
        self.synthesizer = ReportSynthesizer()

    def run(
        self,
        topic: str,
        on_progress: Optional[Callable[[str, str], None]] = None
    ) -> ResearchState:
        """Executes the full end-to-end research workflow."""
        def notify(phase: str, message: str):
            logger.info(f"[{phase}] {message}")
            if on_progress:
                on_progress(phase, message)

        # Create topic-specific output workspace
        slug = re.sub(r"[^\w\-]+", "_", topic.lower())[:40]
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        run_dir = self.output_root / f"{slug}_{timestamp}"
        charts_dir = run_dir / "charts"
        charts_dir.mkdir(parents=True, exist_ok=True)

        visualizer = ChartGenerator(charts_dir)
        compiler = ReportCompiler(run_dir)

        state = ResearchState(topic=topic)
        state.logs.append(f"Initialized research for topic: '{topic}'")

        try:
            # 1. Planning Phase
            notify("PLANNING", "Decomposing research topic into multi-angle queries...")
            queries = self.planner.plan_queries(topic)
            state.planned_queries = queries
            state.logs.append(f"Generated {len(queries)} search angles: {queries}")

            # 2. Search Phase
            notify("SEARCHING", f"Searching web for {len(queries)} perspectives...")
            search_results = self.search_engine.batch_search(queries)
            state.search_results = search_results
            state.logs.append(f"Retrieved {len(search_results)} search results.")

            # 3. Scraping Phase
            notify("SCRAPING", f"Extracting deep content from high-signal web sources...")
            documents = self.scraper.scrape_search_results(search_results)
            state.documents = documents
            state.logs.append(f"Scraped {len(documents)} clean documents.")

            # 4. Citations & Provenance
            notify("CITING", "Registering citation index and source provenance...")
            citations = []
            for idx, doc in enumerate(documents):
                ref_id = f"REF-{idx+1}"
                doc.ref_id = ref_id
                citations.append(Citation(
                    ref_id=ref_id,
                    title=doc.title,
                    url=doc.url,
                    snippet=doc.text[:220].replace("\n", " ")
                ))
            state.citations = citations

            # 5. Synthesis Phase
            notify("SYNTHESIZING", "Synthesizing executive briefing with citation tags...")
            report, chart_specs = self.synthesizer.synthesize(topic, documents, citations)

            # 6. Data Visualization Phase
            notify("VISUALIZING", f"Rendering {len(chart_specs)} analytical charts...")
            rendered_charts = visualizer.generate_all(chart_specs)
            report.charts = rendered_charts
            state.report = report

            # 7. Compilation Phase
            notify("COMPILING", "Compiling publication-ready Markdown and PDF...")
            md_file = compiler.compile_markdown(report)
            pdf_file = compiler.compile_pdf(report)

            notify("COMPLETED", f"Research briefing generated successfully! Location: {run_dir}")
            state.status = "completed"
            state.logs.append(f"Report compiled: {md_file} | PDF: {pdf_file}")

        except Exception as e:
            logger.exception("Research pipeline error:")
            state.status = "failed"
            state.error = str(e)
            notify("FAILED", f"Workflow encountered an error: {e}")

        return state
