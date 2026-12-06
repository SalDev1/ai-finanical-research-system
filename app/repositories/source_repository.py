"""Source repository."""
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models import Source

class SourceRepository:
    def __init__(self, db : AsyncSession):
        self.db = db 

    async def save_source(self, payload : dict) -> Source:
        "Save a new evidence record in the db"
        source_payload = Source(**payload)
        print(f"Saving source record in DB")
        self.db.add(source_payload)
        await self.db.commit()
        await self.db.refresh(source_payload)
        return source_payload

    async def get_source_record(self, source_id : str) -> Source | None:
        "Get source record using it's ID" 
        source_record = await self.db.execute(
            select(Source).where(Source.id == source_id)
        )
        return source_record