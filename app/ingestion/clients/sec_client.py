import httpx
from app.ingestion.company_registry import COMPANIES

class SECClient:
    BASE_URL = "https://data.sec.gov"
    def __init__(self):
        self.headers = {
            "User-Agent": "FinancialResearchSystem salthecoder11@gmail.com"
        }

    # Company facts API endpoint to fetch financial data for a specific company using its CIK (Central Index Key).
    async def get_company_facts(self, cik: str):
        get_company_cik = COMPANIES.get(cik, {}).get("cik", "Unknown CIK")
        print(f"Getting company_cik details ===" , get_company_cik)
        formatted_cik = str(get_company_cik).zfill(10)

        url = (
            f"{self.BASE_URL}/api/xbrl/companyfacts/"
            f"CIK{formatted_cik}.json"
        )

        async with httpx.AsyncClient(
            timeout=30.0,
            headers=self.headers
        ) as client:
            response = await client.get(url)
            response.raise_for_status()
            return {
                "company_name": cik,
                "company_ticker": COMPANIES.get(cik, {}).get("ticker", "Unknown Ticker"),
                "company_cik" : formatted_cik,
                "company_facts": response.json()
            }

    # Submissions API endpoint to get company filling history and metadata
    async def get_submissions(self, cik: str):
        get_company_cik = COMPANIES.get(cik, {}).get("cik", "Unknown CIK")
        formatted_cik = str(get_company_cik).zfill(10)

        url = (
            f"{self.BASE_URL}/submissions/"
            f"CIK{formatted_cik}.json"
        )
        async with httpx.AsyncClient(
            timeout=30.0,
            headers=self.headers
        ) as client:
            response = await client.get(url)
            response.raise_for_status()
            return response.json()

    async def get_actual_filling(self, cik: str, accession_number: str, primary_document: str):
        get_company_cik = COMPANIES.get(cik, {}).get("cik", "Unknown CIK")
        formatted_cik = str(get_company_cik).zfill(10)
        accession_without_dashes = accession_number.replace("-", "")
        url = (
            f"{self.BASE_URL}/Archives/edgar/data/"
            f"{formatted_cik}/{accession_without_dashes}/"
            f"{primary_document}.json"
        )
        async with httpx.AsyncClient(
            timeout=30.0,
            headers=self.headers
        ) as client:
            response = await client.get(url)
            response.raise_for_status()
            return response.json()