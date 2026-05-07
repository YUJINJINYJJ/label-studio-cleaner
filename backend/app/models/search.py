from typing import List, Optional, Any, Literal
from pydantic import BaseModel, Field


class FilterCondition(BaseModel):
    field: str
    operator: Literal["eq", "ne", "gt", "lt", "gte", "lte", "contains", "not_contains", "in", "not_in", "between", "is_null", "is_not_null"]
    value: Any = None


class SearchRequest(BaseModel):
    file_ids: List[str]
    query: str = ""
    filters: List[FilterCondition] = Field(default_factory=list)
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=50, ge=1, le=500)


class SearchResult(BaseModel):
    total: int
    page: int
    page_size: int
    total_pages: int
    records: List[dict]


class FilterField(BaseModel):
    name: str
    type: str
    label: str


class AvailableFiltersResponse(BaseModel):
    fields: List[FilterField]
    labels: List[str]
    annotators: List[int]
