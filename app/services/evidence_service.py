"""Evidence service."""
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models import EvidenceRecord
from app.repositories.evidence_repository import EvidenceRepository

class EvidenceService: 
    def __init__(self, db : AsyncSession):
        self.db=db
        self.repository = EvidenceRepository(db)    

    async def save_new_evidence_record(self, payload : dict) -> EvidenceRecord:
        evidence  = await self.repository.save_evidence(payload)
        return evidence
