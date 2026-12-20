"""Evidence repository."""
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models import EvidenceRecord
from uuid import UUID 

class EvidenceRepository: 
    def __init__(self, db : AsyncSession):
        self.db=db

    async def save_evidence(self, payload : dict) -> EvidenceRecord: 
        """Save a new evidence record in the db"""
        evidence_payload = EvidenceRecord(**payload)
        self.db.add(evidence_payload)
        
        print(f"Saving evidence record in DB")
        await self.db.commit()
        await self.db.refresh(evidence_payload)
        return evidence_payload

    async def get_evidences_by_source_id(self, source_id : UUID) -> list[EvidenceRecord] :
        "Fetch evidence records by source_id"
        db_record = await self.db.execute(
            select(EvidenceRecord)
            .where(EvidenceRecord.source_id == source_id))
    
        evidence_records = db_record.scalars().all()
        return evidence_records
