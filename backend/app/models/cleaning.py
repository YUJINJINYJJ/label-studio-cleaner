from typing import List, Optional, Dict, Any, Literal
from pydantic import BaseModel, Field


class CleaningOperation(BaseModel):
    type: Literal[
        "duplicate_remove",
        "missing_fill",
        "missing_delete",
        "invalid_filter",
        "date_normalize",
        "label_normalize",
        "coordinate_convert",
        "quality_score",
        "batch_update",
    ]
    config: Dict[str, Any] = Field(default_factory=dict)


class CleaningRequest(BaseModel):
    file_ids: List[str]
    operations: List[CleaningOperation]


class CleaningResult(BaseModel):
    original_count: int
    cleaned_count: int
    removed_duplicates: int = 0
    filled_missing: int = 0
    removed_invalid: int = 0
    cleaned_file_id: str
    details: Dict[str, Any] = Field(default_factory=dict)


class DuplicateDetectionResult(BaseModel):
    duplicate_ids: List[str]
    duplicate_count: int
    groups: List[List[Dict[str, Any]]] = Field(default_factory=list)


class MissingValueResult(BaseModel):
    missing_fields: Dict[str, int]
    total_missing: int
    records: List[Dict[str, Any]]


class CoordinateConversionRequest(BaseModel):
    file_id: str
    source_format: Literal["yolo", "coco", "voc", "normalized"]
    target_format: Literal["yolo", "coco", "voc", "normalized"]
    image_width: Optional[int] = None
    image_height: Optional[int] = None


class LabelMappingRequest(BaseModel):
    file_id: str
    mapping: Dict[str, str]
