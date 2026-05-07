from fastapi import APIRouter, HTTPException
from typing import List

from app.services.cleaning_service import get_cleaning_service
from app.models.cleaning import (
    CleaningRequest, CleaningResult,
    DuplicateDetectionResult, MissingValueResult,
    CoordinateConversionRequest, LabelMappingRequest
)

router = APIRouter()
cleaning_service = get_cleaning_service()


@router.post("/apply", response_model=CleaningResult)
async def apply_cleaning(request: CleaningRequest):
    result = await cleaning_service.apply_cleaning(
        request.file_ids,
        [op.model_dump() for op in request.operations]
    )
    return result


@router.get("/preview/{file_id}")
async def preview_file(file_id: str):
    records = await cleaning_service.file_service.get_parsed_data(file_id)
    if records is None:
        raise HTTPException(status_code=404, detail="File not found")
    return {
        "file_id": file_id,
        "record_count": len(records),
        "sample": records[:5]
    }


@router.post("/duplicates", response_model=DuplicateDetectionResult)
async def detect_duplicates(file_ids: List[str]):
    records = await cleaning_service.get_records_from_files(file_ids)
    result = cleaning_service.detect_duplicates(records)
    return result


@router.post("/missing", response_model=MissingValueResult)
async def handle_missing(file_ids: List[str], strategy: str = "delete"):
    records = await cleaning_service.get_records_from_files(file_ids)
    result, filled_count = cleaning_service.handle_missing_values(records, strategy)

    missing_fields = {}
    for record in records:
        for key, value in record.items():
            if value is None or value == "":
                missing_fields[key] = missing_fields.get(key, 0) + 1

    return MissingValueResult(
        missing_fields=missing_fields,
        total_missing=sum(missing_fields.values()),
        records=result
    )


@router.post("/coordinates")
async def convert_coordinates(request: CoordinateConversionRequest):
    records = await cleaning_service.file_service.get_parsed_data(request.file_id)
    if records is None:
        raise HTTPException(status_code=404, detail="File not found")

    converted = cleaning_service.convert_coordinates(
        records,
        request.source_format,
        request.target_format,
        request.image_width or 800,
        request.image_height or 600
    )

    return {"converted_count": len(converted)}


@router.post("/labels")
async def normalize_labels(request: LabelMappingRequest):
    records = await cleaning_service.file_service.get_parsed_data(request.file_id)
    if records is None:
        raise HTTPException(status_code=404, detail="File not found")

    normalized = cleaning_service.normalize_labels(records, request.mapping)
    return {"normalized_count": len(normalized)}
