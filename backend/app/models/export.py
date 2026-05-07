from typing import List, Optional, Dict, Any, Literal
from pydantic import BaseModel, Field


class ExportOptions(BaseModel):
    include_predictions: bool = True
    include_metadata: bool = True
    flatten_annotations: bool = False
    selected_fields: Optional[List[str]] = None


class ExportRequest(BaseModel):
    file_ids: List[str]
    format: Literal["labelstudio_json", "csv", "coco_json"]
    options: ExportOptions = Field(default_factory=ExportOptions)
    search_query: Optional[str] = None
    filters: Optional[List[Dict[str, Any]]] = None


class ExportResult(BaseModel):
    export_file_id: str
    filename: str
    format: str
    record_count: int
    size: int


class ExportFormatInfo(BaseModel):
    format: str
    label: str
    description: str
    extension: str


class ExportFormatsResponse(BaseModel):
    formats: List[ExportFormatInfo]
