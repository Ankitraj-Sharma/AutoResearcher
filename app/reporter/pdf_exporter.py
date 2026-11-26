import os
import uuid
import logging
from xml.sax.saxutils import escape
from typing import Optional

from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    Image,
    HRFlowable,
    KeepTogether
)

from app.models import ResearchReport
from app.config import OUTPUT_DIR

logger = logging.getLogger(__name__)

class PDFReportExporter:
    @staticmethod
    def export(report: ResearchReport) -> Optional[str]:
        """
        Compiles the ResearchReport into an executive, publication-grade PDF briefing.
        Returns the absolute filepath to the generated PDF.
        """
        try:
            OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
            unique_id = uuid.uuid4().hex[:8]
            safe_title = "".join(c for c in report.topic if c.isalnum() or c in (" ", "_")).rstrip()
            pdf_filename = f"report_{safe_title.replace(' ', '_').lower()}_{unique_id}.pdf"
            pdf_filepath = str(OUTPUT_DIR / pdf_filename)

            doc = SimpleDocTemplate(
                pdf_filepath,
                pagesize=letter,
                leftMargin=45,
                rightMargin=45,
                topMargin=45,
                bottomMargin=45
            )

            styles = getSampleStyleSheet()

            # Custom typography styles
            title_style = ParagraphStyle(
                "DocTitle",
                parent=styles["Heading1"],
                fontName="Helvetica-Bold",
                fontSize=20,
                leading=24,
                textColor=colors.HexColor("#0F172A"),
                spaceAfter=6
            )

            subtitle_style = ParagraphStyle(
                "DocSubtitle",
                parent=styles["Normal"],
                fontName="Helvetica",
                fontSize=9,
                leading=12,
                textColor=colors.HexColor("#64748B"),
                spaceAfter=15
            )

            h1_style = ParagraphStyle(
                "SectionH1",
                parent=styles["Heading2"],
                fontName="Helvetica-Bold",
                fontSize=13,
                leading=17,
                textColor=colors.HexColor("#1E3A8A"),
                spaceBefore=12,
                spaceAfter=6
            )

            body_style = ParagraphStyle(
                "DocBody",
                parent=styles["Normal"],
                fontName="Helvetica",
                fontSize=10,
                leading=14.5,
                textColor=colors.HexColor("#334155"),
                spaceAfter=8
            )

            bullet_style = ParagraphStyle(
                "DocBullet",
                parent=styles["Normal"],
                fontName="Helvetica",
                fontSize=9.5,
                leading=14,
                textColor=colors.HexColor("#1E293B"),
                leftIndent=15,
                spaceAfter=4
            )

            callout_style = ParagraphStyle(
                "DocCallout",
                parent=styles["Normal"],
                fontName="Helvetica-Oblique",
                fontSize=9,
                leading=13,
                textColor=colors.HexColor("#475569")
            )

            table_cell_style = ParagraphStyle(
                "TableCell",
                parent=styles["Normal"],
                fontName="Helvetica",
                fontSize=8.5,
                leading=11.5,
                textColor=colors.HexColor("#1E293B")
            )

            table_header_style = ParagraphStyle(
                "TableHeader",
                parent=styles["Normal"],
                fontName="Helvetica-Bold",
                fontSize=9,
                leading=12,
                textColor=colors.white
            )

            story = []

            # Document Title & Metadata
            story.append(Paragraph(escape(report.title), title_style))
            meta_text = f"Topic: {escape(report.topic)} | Generated autonomously by AutoResearcher on {report.generated_at}"
            story.append(Paragraph(meta_text, subtitle_style))
            story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#2563EB"), spaceAfter=14))

            # Executive Summary
            story.append(Paragraph("Executive Summary", h1_style))
            for para in report.executive_summary.split("\n\n"):
                if para.strip():
                    story.append(Paragraph(escape(para.strip()), body_style))
            story.append(Spacer(1, 8))

            # Key Takeaways
            if report.key_takeaways:
                story.append(Paragraph("Strategic Key Takeaways", h1_style))
                for item in report.key_takeaways:
                    bullet_text = f"&bull; {escape(item)}"
                    story.append(Paragraph(bullet_text, bullet_style))
                story.append(Spacer(1, 10))

            # Sections
            for sec in report.sections:
                story.append(Paragraph(escape(sec.heading), h1_style))
                for p in sec.content.split("\n\n"):
                    if p.strip():
                        story.append(Paragraph(escape(p.strip()), body_style))
                story.append(Spacer(1, 8))

            # Comparative Matrix Table
            if report.comparative_table:
                headers = report.comparative_table.get("headers", [])
                rows = report.comparative_table.get("rows", [])
                if headers and rows:
                    story.append(Paragraph("Comparative Analysis Matrix", h1_style))
                    table_data = []
                    # Header row
                    table_data.append([Paragraph(escape(str(h)), table_header_style) for h in headers])
                    # Content rows
                    for row in rows:
                        table_data.append([Paragraph(escape(str(c)), table_cell_style) for c in row])

                    table = Table(table_data, colWidths=[120, 110, 140, 150])
                    table.setStyle(TableStyle([
                        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E3A8A")),
                        ("ALIGN", (0, 0), (-1, -1), "LEFT"),
                        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                        ("BOTTOMPADDING", (0, 0), (-1, 0), 6),
                        ("TOPPADDING", (0, 0), (-1, 0), 6),
                        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#F8FAFC"), colors.white]),
                        ("TOPPADDING", (0, 1), (-1, -1), 5),
                        ("BOTTOMPADDING", (0, 1), (-1, -1), 5),
                    ]))
                    story.append(table)
                    story.append(Spacer(1, 14))

            # Visual Analytics Charts
            if report.charts:
                story.append(Paragraph("Quantitative Visual Analytics", h1_style))
                for chart in report.charts:
                    if chart.filepath and os.path.exists(chart.filepath):
                        chart_elements = [
                            Paragraph(escape(chart.title), h1_style),
                            Spacer(1, 4),
                            Image(chart.filepath, width=480, height=270),
                            Spacer(1, 12)
                        ]
                        story.append(KeepTogether(chart_elements))

            # Grounded References & Citations
            if report.sources:
                story.append(Paragraph("References & Grounded Sources", h1_style))
                for src in report.sources:
                    ref_text = f"<b>[{src.index}]</b> <font color='#1E3A8A'><u><a href='{src.url}'>{escape(src.title)}</a></u></font><br/>"
                    if src.snippet:
                        ref_text += f"<font size='8' color='#64748B'><i>&ldquo;{escape(src.snippet[:220])}...&rdquo;</i></font>"
                    story.append(Paragraph(ref_text, callout_style))
                    story.append(Spacer(1, 5))

            # Build document
            doc.build(story)
            report.pdf_path = pdf_filepath
            logger.info(f"PDF successfully generated at: {pdf_filepath}")
            return pdf_filepath

        except Exception as e:
            logger.error(f"Failed to export PDF: {e}", exc_info=True)
            return None
