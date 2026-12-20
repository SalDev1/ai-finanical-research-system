"""Source repository."""
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models import Source

class SourceRepository:
    def __init__(self, db : AsyncSession):
        self.db = db 

    async def save_source(self, payload : dict) -> Source:
        "Save a new evidence record in the db"
        stmt = (
            insert(Source)
            .values(payload)
            .on_conflict_do_nothing(constraint="uq_source_accession_number")
            .returning(Source)
        )
        result = await self.db.execute(stmt)
        source = result.scalar_one_or_none()
        if source is not None:
            return source
        # Source already exists. Retrieve and return it.
        result = await self.db.execute(
            select(Source).where(
                Source.accession_number == payload["accession_number"]
            )
        )
        source = result.scalar_one_or_none()
        if source is None:
            raise RuntimeError(
                "Source was not inserted or found. "
                f"Accession: {payload['accession_number']}"
            )

        return source
    
    async def get_source_record(self, accession_number : str) -> Source | None:
        "Get source record based on accession number" 
        source_record = await self.db.execute(
            select(Source).where(Source.accession_number == accession_number)
        )
        return source_record.scalar_one_or_none()