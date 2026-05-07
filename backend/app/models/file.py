from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field


class FileInfo(BaseModel):
    id: str
    filename: str
    size: int
    format: str
    uploaded_at: datetime


class FileUploadResponse(BaseModel):
    id: str
    filename: str
    size: int
    status: str


class FileListResponse(BaseModel):
    files: List[FileInfo]
    total: int


class ParseResult(BaseModel):
    file_id: str
    total_records: int
    columns: List[str]
    sample_data: List[dict]


class UploadProgress(BaseModel):
    file_id: str
    filename: str
    progress: float
    status: str


class MergeRequest(BaseModel):
    file_ids: List[str]
    output_filename: str


class MergeResponse(BaseModel):
    merged_file_id: str
    output_filename: str
    total_records: int
