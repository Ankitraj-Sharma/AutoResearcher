import argparse
import sys
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.markdown import Markdown

# Ensure root in sys.path
PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.agent.orchestrator import AutoResearcherOrchestrator

console = Console()

def run_cli():
    parser = argparse.ArgumentParser(description="AutoResearcher: Autonomous Multimodal Research Agent")
    parser.add_argument(
        "--topic",
        "-t",
        type=str,
        help="The research topic to investigate."
    )
    parser.add_argument(
        "--depth",
        "-d",
        type=str,
        default="standard",
        choices=["standard", "deep"],
        help="Research depth: 'standard' (3 angles) or 'deep' (5 angles)"
    )
    args = parser.parse_args()

    console.print(Panel.fit(
        "[bold cyan]AutoResearcher[/bold cyan]: Autonomous Multimodal Research & Intelligence Agent\n"
        "[dim]Agentic Planning • Web Scraping • Citation Grounding • Auto-Charts • Executive Reports[/dim]",
        border_style="cyan"
    ))

    topic = args.topic
    if not topic:
        topic = console.input("[bold yellow]Enter your research topic: [/bold yellow]").strip()

    if not topic:
        console.print("[red]Error: Research topic cannot be empty.[/red]")
        sys.exit(1)

    orchestrator = AutoResearcherOrchestrator()

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        transient=False,
        console=console
    ) as progress:
        task = progress.add_task(f"[cyan]Initializing investigation on: [bold]{topic}[/bold]...", total=100)

        def progress_callback(step: str, status: str, details: str, pct: int):
            progress.update(task, completed=pct, description=f"[{step.upper()}] {details}")

        report = orchestrator.run(topic, depth=args.depth, progress_callback=progress_callback)

    if report:
        console.print("\n[bold green]✓ Research Dossier Completed Successfully![/bold green]\n")
        
        # Print summary preview
        console.print(Panel(
            Markdown(f"### {report.title}\n\n**Executive Summary**\n{report.executive_summary}"),
            title="Executive Summary Preview",
            border_style="green"
        ))

        # Output paths
        console.print("\n[bold]Generated Deliverables:[/bold]")
        console.print(f" • [cyan]Markdown Report:[/cyan] outputs/ (see report_{report.topic[:15].lower().strip().replace(' ', '_')}.md)")
        console.print(f" • [cyan]PDF Document:[/cyan] {report.pdf_path}")
        console.print(f" • [cyan]Data Visualizations:[/cyan] {len(report.charts)} charts rendered in outputs/assets/")
        console.print(f" • [cyan]Sources Analyzed:[/cyan] {len(report.sources)} citations indexed\n")

if __name__ == "__main__":
    run_cli()
