from fastapi import APIRouter, Query

from app.services.export_service import get_export_service
from app.models.export import ExportRequest, ExportResult, ExportFormatsResponse

router = APIRouter()
export_service = get_export_service()


@router.post("", response_model=ExportResult)
async def export_data(request: ExportRequest):
    return await export_service.export(request)


@router.get("/formats", response_model=ExportFormatsResponse)
async def get_formats():
    formats = export_service.get_available_formats()
    return ExportFormatsResponse(formats=formats)
