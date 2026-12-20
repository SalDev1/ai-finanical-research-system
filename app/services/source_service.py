from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories.source_repository import (
    SourceRepository
)
from app.db.models import EvidenceRecord, Source
from app.services.evidence_service import EvidenceService
from uuid import UUID


class SourceService: 
    def __init__(self, db : AsyncSession):
        self.db=db
        self.repository = SourceRepository(db)
        self.evidence_service = EvidenceService(db)

    async def save_source_with_evidence(self, payload : dict) -> Source:
        source_record = await self.repository.save_source(payload)
        # Saving Evidence Record in DB with source id as foreign key reference.
        print(f"Saving evidence record for source id: {source_record.id} and accession number: {source_record.accession_number}")
        evidence_payload = {
            "source_id": source_record.id,
            "evidence_type": "source",
            "content": payload.get('url'),
            "created_at": datetime.now()
        }
        await self.evidence_service.save_new_evidence_record(evidence_payload)
        return source_record

    async def get_source_details_by_accession_number(self, accession_number : str) -> Source:
        source_record = await self.repository.get_source_record(accession_number)
        return source_record
        