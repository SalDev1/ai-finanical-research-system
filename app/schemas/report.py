"""Report schemas."""
from pydantic import BaseModel

# Instead of LLM returning a unpredictable JSON, we can define a schema for predicatable report structure.
class ReportCitation(BaseModel):
    evidence: str
    source_id: str
    citation_text: str

class ReportSection(BaseModel):
    section_id: str
    title: str
    content: str
    citations: list[ReportCitation] = []

class ResearchReport(BaseModel):
    research_job_id: str
    title: str
    executive_summary: str
    sections: list[ReportSection]
    conclusion: str
    limitations: list[str] = []