from typing import List, Optional, Dict, Any, Literal
from pydantic import BaseModel, Field


class DataOverview(BaseModel):
    total_tasks: int
    total_annotations: int
    total_predictions: int
    annotator_count: int
    label_count: int
    file_count: int


class QualityStats(BaseModel):
    missing_value_ratio: float
    duplicate_ratio: float
    invalid_annotation_ratio: float
    average_quality_score: float
    total_missing_values: int
    total_duplicates: int


class AnnotatorStat(BaseModel):
    annotator_id: int
    annotation_count: int
    quality_score: float
    label_counts: Dict[str, int] = Field(default_factory=dict)


class LabelStat(BaseModel):
    label: str
    count: int
    percentage: float


class DataIssue(BaseModel):
    issue_type: str
    task_id: Optional[str] = None
    description: str
    severity: Literal["low", "medium", "high"]


class QualityReport(BaseModel):
    overview: DataOverview
    quality_stats: QualityStats
    annotator_stats: List[AnnotatorStat]
    label_distribution: List[LabelStat]
    issues: List[DataIssue]
