from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models import Company, FinancialFact
from sqlalchemy.dialects.postgresql import insert

class CompanyRepository:
    def __init__(self, db : AsyncSession):
        self.db = db;

    async def create_company(self, payload : dict) -> Company:
        """Save a new company to the database."""

        print(f"Company data received in repository: {payload}")
        company = Company(**payload)
        self.db.add(company)
        await self.db.commit()
        await self.db.refresh(company)
        return company 

    async def get_company_by_name(self, name: str) -> Company | None:
        """Retrieve a company by its name."""
        result = await self.db.execute(
            select(Company).where(Company.name == name)
        )
        return result.scalar_one_or_none()

    async def add_financial_facts(self, records : list[FinancialFact]) -> list[FinancialFact]:
        """Add financial facts to the database."""
        stmt = (
            insert(FinancialFact)
            .values(records)
            .on_conflict_do_nothing(
                constraint="uq_financial_facts_unique_observation"
            )
            .returning(FinancialFact)
        )
        result = await self.db.execute(stmt)
        financial_facts = result.scalars().all()
        return financial_facts

    async def get_financial_facts_by_company_id(self, company_id: int) -> list[FinancialFact]:
        """Retrieve financial facts for a specific company by its ID."""
        result = await self.db.execute(
            select(FinancialFact).where(FinancialFact.company_id == company_id)
        )
        return result.scalars().all()