"""Background job runner."""
import time
from datetime import datetime

from sqlalchemy import select, or_, func, text

from app.analysis.financial_analysis import FinancialAnalysis
from app.db.models import ResearchJob
from app.db.session import AsyncSessionLocal, get_db
from app.ingestion.clients.sec_client import SECClient
from app.ingestion.extractors.financial_extractor import FinancialExtractor
from app.services.company_service import CompanyService
from app.services.research_service import ResearchService
from app.services.source_service import SourceService
from app.services.report_context_builder import ReportContextBuilder
from app.services.report_service import ReportService

# Implementating PostgresDB Backend Job Queue --> Using Postgres SKIP LOCKED Concept which
# helps in achieving atomicity and concurrency control when multiple workers are trying to claim jobs from the queue.

# Func Objective : The worker gets the job ID, commits the claim and can then execute the job outside the transaction.
async def claim_next_job(db, worker_id: str):
    async with AsyncSessionLocal() as db:
        async with db.begin():
            statement = (
                select(ResearchJob)
                .where(
                    ResearchJob.attempt_count
                    < ResearchJob.max_attempts,

                    or_(
                        ResearchJob.status == "queued",
                        (
                            (ResearchJob.status == "running")
                            & (ResearchJob.lease_expires_at < func.now())
                        )
                    )
                )
                .order_by(ResearchJob.created_at)
                .with_for_update(skip_locked=True)
                .limit(1)
            )

            result = await db.execute(statement)
            job = result.scalar_one_or_none()

            if not job:
                return None

            job.status = "running"
            job.current_stage = "executing"
            job.worker_id = worker_id
            job.attempt_count += 1
            # This keeps the lease timestamp based on the PostgresSQL server clock
            job.lease_expires_at = await db.scalar(
                text("SELECT NOW() + INTERVAL '60 seconds'")
            )

            await db.flush()
            return job.id

# Background worker job that process the research jobs stored in the PostgresDB. The worker will claim a job, execute it, and update the job status accordingly.
async def process_job(research_id):
    try:
        job = None
        async with AsyncSessionLocal() as db:
            # All the below lines of code are executed within single DB Async session .
            job = await db.get(ResearchJob, research_id)
            sec = SECClient()
            extractor = FinancialExtractor()
            company_service = CompanyService(db)
            analyzer = FinancialAnalysis()
            research_service = ResearchService(db)
            source_service = SourceService(db)
            report_service = ReportService(db)
            report_builder = ReportContextBuilder(db)

            if not job or job.status != 'running':
                return 
            
            print(f"Processing job {research_id}...")
            #  Simulate research execution
            user_question = job.request_payload.get("question");
            # print(f"Executing research for {user_question}...")

            # Generate Research Plan using QWEN LLM Model
            # generated_research_plan = await research_service.execute_research_plan(user_question)
            # print(f"Generating research plan for {user_question}... , {generated_research_plan}")

            # job.status = "research_plan_generated"
            # job.research_plan = generated_research_plan

            company_name = None;
            
            if "apple" in user_question.lower():
                company_name = "apple"
            if "microsoft" in user_question.lower():
                company_name = "microsoft"

            # Fetch company facts from SEC API and extract financial data using the FinancialExtractor.
            company_facts_results = await sec.get_company_facts(company_name)
            job.status = "company_facts_fetched"
            job.current_stage = "company_facts_fetched"

            # print(f"Fetched facts for {company_name}")

            submissions_results = await sec.get_submissions(company_name)
            job.status = "submissions_fetched"
            job.current_stage = "submissions_fetched"

            # print(f"Fetched submissions for {company_name}")
           
            extract_facts_results = extractor.extract(company_facts_results["company_facts"])
            # print(f"Extracted facts for {company_name}: {extract_facts_results['revenue']}")

            normalized_records = await extractor.normailze_finanical_facts(extract_facts_results, company_facts_results, submissions_results);
            job.status = "data_validation_completed"
            job.current_stage = "data_validation_completed"

            # print(f"Normalized financial facts for {company_name}: {len(normalized_records[0])}")
            company_record = await company_service.create_company({"name": company_name, "ticker": company_facts_results["company_ticker"], "cik": company_facts_results["company_cik"], "created_at": datetime.now()})

            # Saving normalized source records to the database using the SourceService with Evidence
            for source_record in normalized_records[1] :
                await source_service.save_source_with_evidence(source_record)

            # print(f"Saving {len(normalized_records[0])} financial records for company {company_name} to the database.")
            # print(f"Record type: {type(normalized_records[0])}")
            # print(f"First record type: {type(normalized_records[0][0]) if normalized_records[0] else None}")

            # Attaching company_id to each financial record before storing them in the database as foreign key reference.
            for record in normalized_records[0] : 
                source_record = await source_service.repository.get_source_record(record.get("accession_number"))
                record["company_id"] = company_record.id
                record["source_id"] = source_record.id

            # Saving normalized financial records to the database using the CompanyService.
            await company_service.save_financial_records(normalized_records[0])

            job.status = "data_ingestion_completed"
            job.current_stage = "data_ingestion_completed"

            time.sleep(5)
            # # Analyse financial data using the FinancialAnalysis class.
            analysis_results = analyzer.analyze(normalized_records[0])

            print(f"Company record details : {company_record}")

            # Generating Final Research Report
            research_report = await report_service.generate_research_report(company_record, user_question, analysis_results)
            job.status = "research_report_generated"
            job.current_stage = "research_report_generated"
            print(f"Final research report : {research_report['research_question']}") 

            job.status = "completed"
            job.current_stage = "completed"
            job.worker_id = None
            job.lease_expires_at = None

            await db.commit()
            print(f"Job {research_id} completed successfully.")

    except Exception:
        await db.rollback()
        raise 

    finally:
       await db.close()
