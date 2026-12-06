from datetime import date, datetime
from app.ingestion.clients.sec_client import SECClient
from app.ingestion.validators.financial_validators import FinancialValidator
class FinancialExtractor:
    # Fetching financial metrics from the SEC company facts data using predefined tags.
    financial_validator = FinancialValidator()
    sec = SECClient()

    METRIC_TAGS = {
        "revenue": [
            "RevenueFromContractWithCustomerExcludingAssessedTax",
        ],
        "net_income": [
            "NetIncomeLoss"
        ],
        "total_assets": [
            "Assets"
        ],
        "total_liabilities": [
            "Liabilities"
        ],
        "operating_cash_flow": [
            "NetCashProvidedByUsedInOperatingActivities"
        ]
    }

    METRIC_TYPES = {
        "revenue": "duration",
        "net_income": "duration",
        "operating_cash_flow": "duration",
        "total_assets": "instant",
        "total_liabilities": "instant",
    }

    def extract(self, company_facts):
        # This func extracts all the financial metrics of the particular asked company.
        facts = company_facts["facts"]["us-gaap"]
        extracted = {}
        for metric, possible_tags in self.METRIC_TAGS.items():
            for tag in possible_tags:
                if tag in facts:
                    extracted[metric] = facts[tag]
                    break

        return extracted

    def building_sec_url(self, cik : str, accession_number : str) -> str:
        cik = cik.lstrip("0")
        accession_without_dashes = accession_number.replace("-", "")
        return (
            f"https://www.sec.gov/Archives/edgar/data/"
            f"{cik}/{accession_without_dashes}/"
            f"{accession_number}-index.htm"
        )

    def fetch_params_for_filling_report(self, accession_number : str, submission_records : str):
        """Return filing parameters for a matching accession number in recent filings."""
        recent = submission_records.get("filings", {}).get("recent", {})
        accession_numbers = recent.get("accessionNumber", [])
        primary_documents = recent.get("primaryDocument", [])
    
        for index, record in enumerate(accession_numbers):
            if record == accession_number:
                if index < len(primary_documents):
                    return {
                        "accession_number": accession_number,
                        "primary_document": primary_documents[index],
                    }
                return None
        return None


    async def normailze_finanical_facts(self, extracted_facts, company_facts_results, submissions_results): 
        # This func normalizes the extracted financial metrics into a structured format.
        normalized_financial_records = []
        normalized_source_records = []

        for metric, fact_data in extracted_facts.items():
            period_type = self.METRIC_TYPES.get(metric)

            if not period_type:
                continue

            unit = fact_data["units"]

            for observation in fact_data["units"]['USD']:
                # Data Validation: Ensure that the observation has the required fields and valid data.
                if not self.financial_validator.validate(observation, submissions_results):
                    # print(f"Invalid financial record: {observation}")
                    continue

                start = observation.get("start")
                end = observation.get("end")

                # Duration metrics: approximately one fiscal year
                if period_type == "duration":

                    start_date = date.fromisoformat(start)
                    end_date = date.fromisoformat(end)

                    duration = (end_date - start_date).days

                    if not 330 <= duration <= 380:
                        continue

                # Instant metrics: no start date
                elif period_type == "instant":
                    if start:
                        continue

                start_date = datetime.fromisoformat(start) if start else None
                end_date = datetime.fromisoformat(end) if end else None
                filling_date = datetime.fromisoformat(observation.get("filed")) if observation.get("filed") else None

                params_for_filling_report = self.fetch_params_for_filling_report(observation.get("accn"), submissions_results);
                actual_filing = await self.sec.get_actual_filling(company_facts_results["company_cik"], params_for_filling_report["accession_number"], params_for_filling_report["primary_document"])

                print(f"Fetching actual filing report for accession number {observation.get('accn')}, {params_for_filling_report['accession_number']}")

                finanical_fact_record = {
                    "metric": metric,
                    "value": observation["val"],
                    "unit": 'USD',
                    "period_type": period_type,
                    "period_start": start_date,
                    "period_end": end_date,
                    "fiscal_year": observation.get("fy"),
                    "fiscal_period": observation.get("fp"),
                    "filing_type": observation.get("form"),
                    "filing_date": filling_date,
                    "accession_number": observation.get("accn"),
                    "source": "SEC EDGAR",
                    "source_url": actual_filing['url'],
                } 
                source_record = {
                    "title": f"{company_facts_results['company_name']} {observation.get('form')} Filing",
                    "publisher": "SEC EDGAR",
                    "url": actual_filing['url'],
                    "filing_date": filling_date,
                    "accession_number": observation.get("accn"),
                    "form_type" : "10-K",
                    "created_at": datetime.now()
                }
                normalized_source_records.append(source_record)
                normalized_financial_records.append(finanical_fact_record)
 
        return [normalized_financial_records, normalized_source_records]