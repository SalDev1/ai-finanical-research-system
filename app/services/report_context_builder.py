"""Report service."""
from sqlalchemy.ext.asyncio import AsyncSession
# This is responsible for generate a structured dict which later be feeded to the LLM to generate a report.
from app.db.models import FinancialFact
from app.services.company_service import CompanyService
class ReportContextBuilder:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.company_service = CompanyService(db);

    def build_company_context(self, company_details):
        return {
            "company_name": company_details.get("name"),
            "company_cik": company_details.get("cik"),
            "company_ticker": company_details.get("ticker"),
        }

    async def build_financial_facts_context(self, company_name) -> list[FinancialFact]:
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
                "evidence_id": fact.evidence_id
            }
            for fact in financial_facts
        ]

    def build(self, company_details, research_question, analysis_results) -> dict:
        report_context = {
            "company": self.build_company_context(company_details),
            "research_question": research_question,
            "financial_facts": self.build_financial_facts_context(company_details.get("name")),
            "analysis_results": analysis_results,
            "evidence": [],
            "sources": [],
            "research_period": "Last 5 fiscal years"
        }
        return report_context