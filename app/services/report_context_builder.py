"""Report service."""

# This is responsible for generate a structured dict which later be feeded to the LLM to generate a report.
class ReportContextBuilder:
    def build_company_context(self, company_details):
        return {
            "company_name": company_details.get("name"),
            "company_cik": company_details.get("cik"),
            "company_ticker": company_details.get("ticker"),
        }

    def build(self, company_details, research_question, financial_facts, analysis_results, evidence, sources):
        report_context = {
            "company": self.build_company_context(company_details),
            "research_question": research_question,
            "financial_facts": [],
            "analysis_results": [],
            "evidence": [],
            "sources": [],
            "research_period": "Last 5 fiscal years"
        }
        return report_context