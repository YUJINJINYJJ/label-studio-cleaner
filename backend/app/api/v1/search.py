from fastapi import APIRouter, Query
from typing import List

from app.services.search_service import get_search_service
from app.models.search import SearchRequest, SearchResult, AvailableFiltersResponse

router = APIRouter()
search_service = get_search_service()


@router.post("", response_model=SearchResult)
async def search(request: SearchRequest):
    return await search_service.search(request)


@router.get("/filters", response_model=AvailableFiltersResponse)
async def get_filters(file_ids: List[str] = Query(...)):
    result = await search_service.get_available_filters(file_ids)
    return result
