import os
import uuid
import logging
from typing import List, Optional
import matplotlib
matplotlib.use("Agg")  # Non-interactive backend
import matplotlib.pyplot as plt
from app.config import ASSETS_DIR
from app.models import ChartData

logger = logging.getLogger(__name__)

# Modern corporate visual styling
PALETTE = ["#2563EB", "#10B981", "#F59E0B", "#EF4444", "#8B5CF6", "#06B6D4", "#EC4899", "#84CC16"]

class VisualAnalyticsGenerator:
    @staticmethod
    def render_chart(chart: ChartData) -> Optional[str]:
        """
        Renders a publication-grade chart and returns the saved PNG filepath.
        """
        try:
            fig, ax = plt.subplots(figsize=(8, 4.8), dpi=150)
            fig.patch.set_facecolor("#FFFFFF")
            ax.set_facecolor("#FAFAFA")

            # Remove top and right spines
            ax.spines["top"].set_visible(False)
            ax.spines["right"].set_visible(False)
            ax.spines["left"].set_color("#CCCCCC")
            ax.spines["bottom"].set_color("#CCCCCC")
            ax.grid(axis="y", linestyle="--", alpha=0.5, color="#DDDDDD")

            num_items = len(chart.categories)
            colors = PALETTE[:num_items] if num_items <= len(PALETTE) else PALETTE * (num_items // len(PALETTE) + 1)

            if chart.chart_type == "bar":
                bars = ax.bar(chart.categories, chart.values, color=colors[:num_items], width=0.55, edgecolor="none", zorder=3)
                # Value labels on top of bars
                for bar in bars:
                    yval = bar.get_height()
                    ax.text(
                        bar.get_x() + bar.get_width() / 2.0,
                        yval + (max(chart.values) * 0.015 if chart.values else 0.5),
                        f"{yval:g}",
                        ha="center",
                        va="bottom",
                        fontsize=9,
                        fontweight="bold",
                        color="#333333"
                    )
                plt.xticks(rotation=15, ha="right", fontsize=9, color="#444444")

            elif chart.chart_type == "horizontal_bar":
                ax.grid(axis="x", linestyle="--", alpha=0.5, color="#DDDDDD")
                bars = ax.barh(chart.categories, chart.values, color=colors[:num_items], height=0.55, zorder=3)
                for bar in bars:
                    xval = bar.get_width()
                    ax.text(
                        xval + (max(chart.values) * 0.015 if chart.values else 0.5),
                        bar.get_y() + bar.get_height() / 2.0,
                        f" {xval:g}",
                        ha="left",
                        va="center",
                        fontsize=9,
                        fontweight="bold",
                        color="#333333"
                    )
                plt.yticks(fontsize=9, color="#444444")

            elif chart.chart_type == "line":
                ax.plot(chart.categories, chart.values, color="#2563EB", marker="o", linewidth=2.5, markersize=6, zorder=4)
                for x, y in zip(chart.categories, chart.values):
                    ax.annotate(f"{y:g}", (x, y), textcoords="offset points", xytext=(0, 7), ha="center", fontsize=9, fontweight="bold")
                plt.xticks(rotation=15, ha="right", fontsize=9, color="#444444")

            elif chart.chart_type == "pie":
                ax.clear()
                ax.axis("off")
                wedges, texts, autotexts = ax.pie(
                    chart.values,
                    labels=chart.categories,
                    autopct="%1.1f%%",
                    colors=colors[:num_items],
                    startangle=140,
                    textprops=dict(color="#333333", fontsize=9),
                    wedgeprops=dict(width=0.45, edgecolor="white", linewidth=2)  # Donut
                )
                plt.setp(autotexts, size=9, weight="bold", color="white")

            if chart.xlabel and chart.chart_type != "pie":
                ax.set_xlabel(chart.xlabel, fontsize=10, fontweight="bold", color="#333333", labelpad=8)
            if chart.ylabel and chart.chart_type != "pie":
                ax.set_ylabel(chart.ylabel, fontsize=10, fontweight="bold", color="#333333", labelpad=8)

            ax.set_title(chart.title, fontsize=12, fontweight="bold", color="#111827", pad=14)

            plt.tight_layout()

            # Ensure assets dir exists
            ASSETS_DIR.mkdir(parents=True, exist_ok=True)
            unique_id = uuid.uuid4().hex[:8]
            clean_title = "".join(c for c in chart.title if c.isalnum() or c in (" ", "_")).rstrip()
            filename = f"chart_{clean_title.replace(' ', '_').lower()}_{unique_id}.png"
            output_filepath = str(ASSETS_DIR / filename)

            fig.savefig(output_filepath, dpi=150, bbox_inches="tight", facecolor=fig.get_facecolor(), edgecolor="none")
            plt.close(fig)

            chart.filepath = output_filepath
            return output_filepath

        except Exception as e:
            logger.error(f"Failed to generate chart '{chart.title}': {e}")
            plt.close()
            return None
