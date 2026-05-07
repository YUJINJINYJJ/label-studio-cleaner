from datetime import datetime
from typing import Optional, List, Any, Dict
from pydantic import BaseModel, Field


class LabelStudioAnnotation(BaseModel):
    id: Optional[int] = None
    result: List[Dict[str, Any]] = Field(default_factory=list)
    completed_by: Optional[int] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    lead_time: Optional[float] = None


class LabelStudioPrediction(BaseModel):
    id: Optional[int] = None
    result: List[Dict[str, Any]] = Field(default_factory=list)
    score: Optional[float] = None
    created_at: Optional[datetime] = None


class LabelStudioTask(BaseModel):
    id: int
    data: Dict[str, Any]
    annotations: List[LabelStudioAnnotation] = Field(default_factory=list)
    predictions: List[LabelStudioPrediction] = Field(default_factory=list)
    completed_by: Optional[int] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    was_cancelled: Optional[bool] = False
    ground_truth: Optional[bool] = False


class LabelStudioExport(BaseModel):
    tasks: List[LabelStudioTask]
    total: int
    task_count: Optional[int] = None

    class Config:
        arbitrary_types_allowed = True


class ParsedDataRecord(BaseModel):
    task_id: int
    source: str
    data: Dict[str, Any]
    annotations: List[Dict[str, Any]] = Field(default_factory=list)
    predictions: List[Dict[str, Any]] = Field(default_factory=list)
    created_at: Optional[datetime] = None
