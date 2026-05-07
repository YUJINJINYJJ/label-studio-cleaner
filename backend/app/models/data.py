from datetime import datetime
from typing import Optional, List, Any, Dict
from pydantic import BaseModel, Field


class AnnotationTask(BaseModel):
    id: str
    data: Dict[str, Any]
    annotations: List[Dict[str, Any]] = []
    predictions: List[Dict[str, Any]] = []
    completed_by: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class LabelStudioData(BaseModel):
    id: str
    task_id: str
    image_url: Optional[str] = None
    text: Optional[str] = None
    annotations: List[Dict[str, Any]] = Field(default_factory=list)
    annotator: Optional[str] = None
    created_at: Optional[datetime] = None


class DataRecord(BaseModel):
    id: str
    source_file: str
    row_data: Dict[str, Any]
    annotations: List[Dict[str, Any]] = Field(default_factory=list)
    quality_score: Optional[float] = None
    is_valid: bool = True
    validation_errors: List[str] = Field(default_factory=list)
