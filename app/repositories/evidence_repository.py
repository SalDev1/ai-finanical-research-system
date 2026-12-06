"""Evidence repository."""
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models import EvidenceRecord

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
