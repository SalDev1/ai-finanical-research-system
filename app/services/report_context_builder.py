"""Report service."""
from sqlalchemy.ext.asyncio import AsyncSession
# This is responsible for generate a structured dict which later be feeded to the LLM to generate a report.
from app.services.company_service import CompanyService
from app.services.evidence_service import EvidenceService
from app.services.source_service import SourceService
class ReportContextBuilder:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.company_service = CompanyService(db);
        self.evidence_service = EvidenceService(db);
        self.source_service = SourceService(db)

    def build_company_context(self, company_details):
        return {
            "company_name": company_details.name,
            "company_cik": company_details.cik,
            "company_ticker": company_details.ticker,
        }

    async def build_financial_facts_context(self, company_name) -> list[dict]:
        # Fetch financial facts for the company from the database.
        financial_facts = await self.company_service.get_financial_records(company_name)
        return [ 
            {
                "metric": fact.metric,
                "value": fact.value,
                "unit": fact.unit,
                "period_start": fact.period_start,
                "period_end": fact.period_end,
                "fiscal_year": fact.fiscal_year,
                "source_id": fact.source_id,
                "accession_number" : fact.accession_number
            }
            for fact in financial_facts
        ]

    async def build_sources_context(self, financial_facts) -> list[dict]:
        sources = []
        for fact in financial_facts:
            if fact.get("source_id"):
                source = await self.source_service.get_source_details_by_accession_number(fact["accession_number"])
                if source:
                    sources.append({
                        "source_id": source.id,
                        "source_title": source.title,
                        "source_url": source.url,
                        "source_form_type": source.form_type,
                        "source_accession_number": source.accession_number
                    })
        return sources

    async def build_evidences_context(self, sources) -> list[dict]:
        evidence_context = []
        for source in sources:
            if(source.get('source_id')): 
                evidence_records = await self.evidence_service.get_evidences_by_source_id(source["source_id"])

                for evidence_rec in evidence_records :
                    evidence_context.append({
                        "evidence_id": evidence_rec.id,
                        "evidence_description": evidence_rec.content,
                        "evidence_source_id": evidence_rec.source_id
                })
        return evidence_context

    async def build(self, company_details, research_question, analysis_results) -> dict:
        financial_facts = await self.build_financial_facts_context(company_details.name)
        source_context_details = await self.build_sources_context(financial_facts)
        evidence_context_details = await self.build_evidences_context(source_context_details)

        report_context = {
            "company": self.build_company_context(company_details),
            "research_question": research_question,
            "financial_facts": financial_facts,
            "analysis_results": analysis_results,
            "evidence": evidence_context_details,
            "sources": source_context_details,
            "research_period": "Last 5 fiscal years"
        }
        return report_context