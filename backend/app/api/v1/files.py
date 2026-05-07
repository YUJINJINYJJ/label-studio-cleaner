from fastapi import APIRouter, UploadFile, File, HTTPException, Query
from typing import List
from app.services.file_service import get_file_service
from app.models.file import FileUploadResponse, FileListResponse, MergeRequest, MergeResponse

router = APIRouter()
file_service = get_file_service()


@router.post("/upload", response_model=FileUploadResponse)
async def upload_file(file: UploadFile = File(...)):
    content = await file.read()
    return await file_service.upload_file(file.filename, content)


@router.post("/upload/batch")
async def upload_batch(files: List[UploadFile] = File(...)):
    results = []
    for file in files:
        content = await file.read()
        result = await file_service.upload_file(file.filename, content)
        results.append(result)
    return {"files": results, "total": len(results)}


@router.get("", response_model=FileListResponse)
async def list_files():
    return file_service.list_files()


@router.get("/{file_id}/preview")
async def get_preview(file_id: str, limit: int = Query(default=10, ge=1, le=100)):
    preview = await file_service.get_preview(file_id, limit)
    if preview is None:
        raise HTTPException(status_code=404, detail="File not found")
    return preview


@router.delete("/{file_id}")
async def delete_file(file_id: str):
    success = await file_service.delete_file(file_id)
    if not success:
        raise HTTPException(status_code=404, detail="File not found")
    return {"status": "deleted", "file_id": file_id}


@router.post("/merge", response_model=MergeResponse)
async def merge_files(request: MergeRequest):
    if len(request.file_ids) < 2:
        raise HTTPException(status_code=400, detail="At least 2 files required for merge")
    result = await file_service.merge_files(request.file_ids, request.output_filename)
    return MergeResponse(**result)
