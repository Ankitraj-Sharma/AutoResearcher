from pathlib import Path
from typing import List, Optional
import matplotlib
matplotlib.use("Agg")  # Non-interactive backend
import matplotlib.pyplot as plt
from app.agent.state import ChartSpec

class ChartGenerator:
    """Generates publication-quality charts for research reports."""

    def __init__(self, output_dir: Path):
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def generate_chart(self, spec: ChartSpec) -> ChartSpec:
        """Renders and saves a chart based on ChartSpec."""
        fig, ax = plt.subplots(figsize=(8, 4.5), dpi=200)
        
        # Color palette
        colors = ["#2563eb", "#3b82f6", "#60a5fa", "#93c5fd", "#1d4ed8", "#1e40af"]
        
        # Ensure we don't have empty data
        labels = spec.labels or ["Category A", "Category B"]
        values = spec.values or [10.0, 20.0]
        
        bar_colors = [colors[i % len(colors)] for i in range(len(labels))]

        if spec.chart_type == "horizontal_bar":
            bars = ax.barh(labels, values, color=bar_colors, edgecolor="none", height=0.55)
            ax.set_xlabel(spec.x_label or "Value", fontsize=11, fontweight="bold", color="#1e293b")
            ax.set_ylabel(spec.y_label or "", fontsize=11, fontweight="bold", color="#1e293b")
            ax.bar_label(bars, padding=4, fmt="%.1f", fontsize=9, color="#334155")
            ax.invert_yaxis()
        elif spec.chart_type == "line":
            ax.plot(labels, values, marker="o", linewidth=2.5, color="#2563eb", markersize=6)
            ax.set_xlabel(spec.x_label or "Timeline / Category", fontsize=11, fontweight="bold", color="#1e293b")
            ax.set_ylabel(spec.y_label or "Value", fontsize=11, fontweight="bold", color="#1e293b")
            for x, y in zip(labels, values):
                ax.annotate(f"{y:.1f}", (x, y), textcoords="offset points", xytext=(0, 7), ha="center", fontsize=9)
        else: # Default vertical bar
            bars = ax.bar(labels, values, color=bar_colors, edgecolor="none", width=0.55)
            ax.set_xlabel(spec.x_label or "Category", fontsize=11, fontweight="bold", color="#1e293b")
            ax.set_ylabel(spec.y_label or "Value", fontsize=11, fontweight="bold", color="#1e293b")
            ax.bar_label(bars, padding=3, fmt="%.1f", fontsize=9, color="#334155")

        # Styling
        ax.set_title(spec.title, fontsize=13, fontweight="bold", pad=15, color="#0f172a")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_color("#cbd5e1")
        ax.spines["bottom"].set_color("#cbd5e1")
        ax.grid(axis="y" if spec.chart_type != "horizontal_bar" else "x", linestyle="--", alpha=0.4, color="#cbd5e1")
        
        plt.tight_layout()

        # Save file
        filename = spec.filename if spec.filename.endswith(".png") else f"{spec.filename}.png"
        filepath = self.output_dir / filename
        plt.savefig(filepath, dpi=200, bbox_inches="tight")
        plt.close(fig)

        spec.filepath = str(filepath)
        return spec

    def generate_all(self, specs: List[ChartSpec]) -> List[ChartSpec]:
        rendered = []
        for s in specs:
            try:
                rendered.append(self.generate_chart(s))
            except Exception as e:
                print(f"Error rendering chart {s.title}: {e}")
        return rendered
