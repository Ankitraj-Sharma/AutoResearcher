from datetime import datetime
from typing import List, Dict, Optional, Any
from pydantic import BaseModel, Field

class Citation(BaseModel):
    ref_id: str
    title: str
    url: str
    snippet: str = ""
    accessed_at: str = Field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M"))

class SearchResult(BaseModel):
    query: str
    title: str
    url: str
    snippet: str

class ScrapedDocument(BaseModel):
    url: str
    title: str
    text: str
    word_count: int = 0
    ref_id: Optional[str] = None

class ChartSpec(BaseModel):
    chart_type: str = "bar" # bar, horizontal_bar, line
    title: str
    labels: List[str]
    values: List[float]
    x_label: str = ""
    y_label: str = ""
    filename: str = "chart.png"
    filepath: Optional[str] = None

class ReportSection(BaseModel):
    title: str
    content: str
    subsections: List[Dict[str, str]] = Field(default_factory=list)

class ResearchReport(BaseModel):
    topic: str
    title: str
    executive_summary: str
    key_findings: List[str]
    sections: List[ReportSection]
    comparative_table: Optional[Dict[str, Any]] = None
    charts: List[ChartSpec] = Field(default_factory=list)
    citations: List[Citation] = Field(default_factory=list)
    generated_at: str = Field(default_factory=lambda: datetime.now().strftime("%B %d, %Y"))

class ResearchState(BaseModel):
    topic: str
    status: str = "initialized"
    planned_queries: List[str] = Field(default_factory=list)
    search_results: List[SearchResult] = Field(default_factory=list)
    documents: List[ScrapedDocument] = Field(default_factory=list)
    citations: List[Citation] = Field(default_factory=list)
    report: Optional[ResearchReport] = None
    logs: List[str] = Field(default_factory=list)
    error: Optional[str] = None
