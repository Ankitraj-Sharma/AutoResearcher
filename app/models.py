from typing import List, Dict, Optional, Any
from pydantic import BaseModel, Field
from datetime import datetime

class SourceDocument(BaseModel):
    index: int
    title: str
    url: str
    snippet: str
    content: str = ""
    source_type: str = "web"  # "web" or "pdf"

class SubQuery(BaseModel):
    query: str
    dimension: str
    rationale: str

class ResearchPlan(BaseModel):
    topic: str
    depth: str = "standard"  # "standard" or "deep"
    sub_queries: List[SubQuery] = Field(default_factory=list)
    created_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())

class ChartData(BaseModel):
    chart_type: str = "bar"  # "bar", "horizontal_bar", "line", "pie"
    title: str
    xlabel: Optional[str] = None
    ylabel: Optional[str] = None
    categories: List[str]
    values: List[float]
    series_name: Optional[str] = None
    filepath: Optional[str] = None

class ReportSection(BaseModel):
    heading: str
    content: str
    subsections: Optional[List[Dict[str, str]]] = None

class KPIMetric(BaseModel):
    label: str
    value: str
    delta: Optional[str] = None
    icon: Optional[str] = "📊"

class ResearchReport(BaseModel):
    topic: str
    title: str
    executive_summary: str
    key_takeaways: List[str] = Field(default_factory=list)
    sections: List[ReportSection] = Field(default_factory=list)
    comparative_table: Optional[Dict[str, Any]] = None  # {"headers": [...], "rows": [[...], ...]}
    charts: List[ChartData] = Field(default_factory=list)
    sources: List[SourceDocument] = Field(default_factory=list)
    kpi_metrics: List[KPIMetric] = Field(default_factory=list)
    executive_thread: str = ""
    audio_briefing_script: str = ""
    markdown_content: str = ""
    pdf_path: Optional[str] = None
    docx_path: Optional[str] = None
    generated_at: str = Field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

class AgentProgressUpdate(BaseModel):
    step: str
    status: str
    details: str
    progress_percentage: int
