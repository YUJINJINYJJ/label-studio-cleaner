from typing import List, Dict, Any, Optional
import math

from app.services.file_service import get_file_service
from app.models.search import SearchRequest, SearchResult, FilterCondition


class SearchService:
    def __init__(self):
        self.file_service = get_file_service()

    async def get_all_records(self, file_ids: List[str]) -> List[Dict[str, Any]]:
        all_records = []
        for file_id in file_ids:
            records = await self.file_service.get_parsed_data(file_id)
            if records:
                for record in records:
                    record['_source_file'] = file_id
                all_records.extend(records)
        return all_records

    def apply_query(self, records: List[dict], query: str) -> List[dict]:
        if not query:
            return records

        query_lower = query.lower()
        result = []

        for record in records:
            searchable_text = self._extract_text(record)
            if query_lower in searchable_text.lower():
                result.append(record)

        return result

    def _extract_text(self, record: dict) -> str:
        parts = []
        for value in record.values():
            if isinstance(value, str):
                parts.append(value)
            elif isinstance(value, (int, float)):
                parts.append(str(value))
            elif isinstance(value, dict):
                parts.append(self._extract_text(value))
            elif isinstance(value, list):
                for item in value:
                    if isinstance(item, str):
                        parts.append(item)
                    elif isinstance(item, dict):
                        parts.append(self._extract_text(item))
        return ' '.join(parts)

    def apply_filters(self, records: List[dict], filters: List[FilterCondition]) -> List[dict]:
        for f in filters:
            records = self._apply_single_filter(records, f)
        return records

    def _apply_single_filter(self, records: List[dict], filter_cond: FilterCondition) -> List[dict]:
        field = filter_cond.field
        operator = filter_cond.operator
        value = filter_cond.value

        result = []
        for record in records:
            field_value = self._get_nested_value(record, field)

            if operator == 'eq':
                if field_value == value:
                    result.append(record)
            elif operator == 'ne':
                if field_value != value:
                    result.append(record)
            elif operator == 'gt':
                if field_value is not None and field_value > value:
                    result.append(record)
            elif operator == 'lt':
                if field_value is not None and field_value < value:
                    result.append(record)
            elif operator == 'gte':
                if field_value is not None and field_value >= value:
                    result.append(record)
            elif operator == 'lte':
                if field_value is not None and field_value <= value:
                    result.append(record)
            elif operator == 'contains':
                if field_value is not None and str(value).lower() in str(field_value).lower():
                    result.append(record)
            elif operator == 'not_contains':
                if field_value is None or str(value).lower() not in str(field_value).lower():
                    result.append(record)
            elif operator == 'in':
                if field_value in value:
                    result.append(record)
            elif operator == 'not_in':
                if field_value not in value:
                    result.append(record)
            elif operator == 'between':
                if field_value is not None and value[0] <= field_value <= value[1]:
                    result.append(record)
            elif operator == 'is_null':
                if field_value is None or field_value == '':
                    result.append(record)
            elif operator == 'is_not_null':
                if field_value is not None and field_value != '':
                    result.append(record)

        return result

    def _get_nested_value(self, record: dict, field: str) -> Any:
        parts = field.split('.')
        value = record
        for part in parts:
            if isinstance(value, dict):
                value = value.get(part)
            else:
                return None
        return value

    def filter_by_annotator(self, records: List[dict], annotator_ids: List[int]) -> List[dict]:
        return [r for r in records if r.get('completed_by') in annotator_ids]

    def filter_by_label(self, records: List[dict], labels: List[str]) -> List[dict]:
        result = []
        for record in records:
            annotations = record.get('annotations', [])
            for ann in annotations:
                if 'result' in ann:
                    for res in ann['result']:
                        if 'value' in res:
                            value = res['value']
                            if 'choices' in value:
                                if any(l in value['choices'] for l in labels):
                                    result.append(record)
                                    break
                            if 'rectanglelabels' in value:
                                if any(l in value['rectanglelabels'] for l in labels):
                                    result.append(record)
                                    break
        return result

    def filter_by_quality(self, records: List[dict], min_score: float = 0, max_score: float = 100) -> List[dict]:
        return [r for r in records if min_score <= r.get('quality_score', 100) <= max_score]

    def filter_by_bbox_size(self, records: List[dict], min_area: float = 0, max_area: float = float('inf')) -> List[dict]:
        result = []
        for record in records:
            annotations = record.get('annotations', [])
            for ann in annotations:
                if 'result' in ann:
                    for res in ann['result']:
                        if 'value' in res:
                            value = res['value']
                            if 'width' in value and 'height' in value:
                                area = value['width'] * value['height']
                                if min_area <= area <= max_area:
                                    result.append(record)
                                    break
        return result

    async def search(self, request: SearchRequest) -> SearchResult:
        records = await self.get_all_records(request.file_ids)

        records = self.apply_query(records, request.query)
        records = self.apply_filters(records, request.filters)

        total = len(records)
        total_pages = math.ceil(total / request.page_size) if total > 0 else 1

        start_idx = (request.page - 1) * request.page_size
        end_idx = start_idx + request.page_size
        page_records = records[start_idx:end_idx]

        return SearchResult(
            total=total,
            page=request.page,
            page_size=request.page_size,
            total_pages=total_pages,
            records=page_records
        )

    async def get_available_filters(self, file_ids: List[str]) -> Dict[str, Any]:
        records = await self.get_all_records(file_ids)

        labels = set()
        annotators = set()
        fields = {}

        for record in records:
            annotations = record.get('annotations', [])
            for ann in annotations:
                if 'result' in ann:
                    for res in ann['result']:
                        if 'value' in res:
                            value = res['value']
                            if 'choices' in value:
                                labels.update(value['choices'])
                            if 'rectanglelabels' in value:
                                labels.update(value['rectanglelabels'])

            if 'completed_by' in record:
                annotators.add(record['completed_by'])

            for key in record.keys():
                if key not in fields:
                    sample_value = record[key]
                    if isinstance(sample_value, str):
                        fields[key] = 'string'
                    elif isinstance(sample_value, (int, float)):
                        fields[key] = 'number'
                    elif isinstance(sample_value, bool):
                        fields[key] = 'boolean'
                    elif isinstance(sample_value, list):
                        fields[key] = 'array'
                    elif isinstance(sample_value, dict):
                        fields[key] = 'object'

        return {
            'fields': [{'name': k, 'type': v, 'label': k} for k, v in fields.items()],
            'labels': sorted(list(labels)),
            'annotators': sorted(list(annotators))
        }


search_service = SearchService()


def get_search_service() -> SearchService:
    return search_service
