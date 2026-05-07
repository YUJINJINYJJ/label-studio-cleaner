from fastapi import APIRouter, Query
from typing import List

from app.services.quality_service import get_quality_service
from app.models.quality import QualityReport

router = APIRouter()
quality_service = get_quality_service()


@router.get("/report", response_model=QualityReport)
async def get_report(file_ids: List[str] = Query(...)):
    return await quality_service.generate_report(file_ids)


@router.get("/overview")
async def get_overview(file_ids: List[str] = Query(...)):
    records = await quality_service.get_records(file_ids)
    overview = quality_service.calculate_overview(records, len(file_ids))
    return overview


@router.get("/stats")
async def get_stats(file_ids: List[str] = Query(...)):
    records = await quality_service.get_records(file_ids)
    stats = quality_service.calculate_quality_stats(records)
    return stats
