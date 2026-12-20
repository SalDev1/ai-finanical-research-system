from sqlalchemy.ext.asyncio import AsyncSession
from app.services.report_context_builder import ReportContextBuilder
from app.services.report_generator import ReportGenerator
from app.llm.llm_instance import llm_huggingface_client

class ReportService : 
    def __init__(self, db : AsyncSession):
        self.db = db
        self.report_context_builder = ReportContextBuilder(db)
        self.report_generator = ReportGenerator(llm_huggingface_client)

    async def generate_research_report(self, company_record, user_question, analysis_results):
        # Build research context for the final research report.
        research_report_context = await self.report_context_builder.build(company_record, user_question, analysis_results)
        print(f"Final research report : {research_report_context['research_question']}") 
        await self.report_generator.generate_report(research_report_context)
        pass