import os
import sys
from pathlib import Path

# Add project root to sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from app.agent.orchestrator import AutoResearcherOrchestrator

def test_full_pipeline():
    print("==================================================")
    print("Testing AutoResearcher End-to-End Pipeline...")
    print("==================================================")

    test_topic = "Next-Generation Solid-State Battery Commercialization"

    def progress_tracker(step: str, status: str, details: str, pct: int):
        print(f"[{pct}%] [{step.upper()}] {details}")

    orchestrator = AutoResearcherOrchestrator(
        api_key=None,  # Test deterministic robust mode
        max_search_results=2
    )

    report = orchestrator.run(
        topic=test_topic,
        depth="standard",
        progress_callback=progress_tracker
    )

    print("\n--- Execution Finished ---")
    print(f"Title: {report.title}")
    print(f"Sources gathered: {len(report.sources)}")
    print(f"Charts generated: {len(report.charts)}")
    for c in report.charts:
        print(f"  Chart File: {c.filepath} (Exists: {os.path.exists(c.filepath) if c.filepath else False})")
    print(f"PDF Path: {report.pdf_path} (Exists: {os.path.exists(report.pdf_path) if report.pdf_path else False})")

    assert len(report.sources) > 0, "No sources were retrieved!"
    assert len(report.sections) > 0, "No sections were generated!"
    assert report.pdf_path and os.path.exists(report.pdf_path), "PDF report was not generated!"
    print("\n>>> ALL PIPELINE TESTS PASSED SUCCESSFULLY! <<<\n")

if __name__ == "__main__":
    test_full_pipeline()
