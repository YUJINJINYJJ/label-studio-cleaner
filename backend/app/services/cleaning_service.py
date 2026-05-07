from typing import List, Dict, Any, Optional
from datetime import datetime
import json
import hashlib

from app.services.file_service import get_file_service


class CleaningService:
    def __init__(self):
        self.file_service = get_file_service()

    async def get_records_from_files(self, file_ids: List[str]) -> List[Dict[str, Any]]:
        all_records = []
        for file_id in file_ids:
            records = await self.file_service.get_parsed_data(file_id)
            if records:
                for record in records:
                    record['_source_file'] = file_id
                all_records.extend(records)
        return all_records

    def detect_duplicates(self, records: List[dict]) -> Dict[str, Any]:
        seen = {}
        duplicates = []

        for record in records:
            key_fields = ['data_image' if 'data_image' in record else 'data_text',
                          'task_id', 'data_filename']
            key_values = []
            for field in key_fields:
                if field in record and record[field]:
                    key_values.append(str(record[field]))

            if key_values:
                key = hashlib.md5('|'.join(key_values).encode()).hexdigest()
                if key in seen:
                    duplicates.append({
                        'original_id': seen[key],
                        'duplicate_id': record.get('task_id') or record.get('id'),
                        'record': record
                    })
                else:
                    seen[key] = record.get('task_id') or record.get('id')

        duplicate_ids = [d['duplicate_id'] for d in duplicates]
        return {
            'duplicate_ids': duplicate_ids,
            'duplicate_count': len(duplicate_ids),
            'groups': []
        }

    def remove_duplicates(self, records: List[dict], keep: str = "first") -> List[dict]:
        seen = {}
        result = []

        if keep == "last":
            records = reversed(records)

        for record in records:
            key_fields = ['data_image' if 'data_image' in record else 'data_text',
                          'task_id', 'data_filename']
            key_values = []
            for field in key_fields:
                if field in record and record[field]:
                    key_values.append(str(record[field]))

            if key_values:
                key = hashlib.md5('|'.join(key_values).encode()).hexdigest()
                if key not in seen:
                    seen[key] = True
                    result.append(record)

        return result

    def handle_missing_values(self, records: List[dict], strategy: str = "delete") -> List[dict]:
        result = []
        filled_count = 0

        for record in records:
            has_missing = False
            for key, value in record.items():
                if value is None or value == "" or value == []:
                    has_missing = True
                    if strategy == "fill_empty":
                        record[key] = ""
                        filled_count += 1
                    elif strategy == "fill_null":
                        record[key] = None
                        filled_count += 1

            if strategy == "delete":
                if not has_missing:
                    result.append(record)
            else:
                result.append(record)

        return result, filled_count

    def filter_invalid(self, records: List[dict]) -> List[dict]:
        valid_records = []
        for record in records:
            if record.get('annotations') is not None or record.get('data'):
                valid_records.append(record)
        return valid_records

    def normalize_dates(self, records: List[dict], field: str = "created_at", target_format: str = "%Y-%m-%dT%H:%M:%SZ") -> List[dict]:
        for record in records:
            if field in record and record[field]:
                try:
                    if isinstance(record[field], str):
                        dt = datetime.fromisoformat(record[field].replace('Z', '+00:00'))
                        record[field] = dt.strftime(target_format)
                except (ValueError, AttributeError):
                    pass
        return records

    def normalize_labels(self, records: List[dict], mapping: Dict[str, str]) -> List[dict]:
        for record in records:
            annotations = record.get('annotations', [])
            if isinstance(annotations, list):
                for ann in annotations:
                    if 'result' in ann and isinstance(ann['result'], list):
                        for result in ann['result']:
                            if 'value' in result and 'choices' in result['value']:
                                choices = result['value']['choices']
                                result['value']['choices'] = [mapping.get(c, c) for c in choices]
                            elif 'value' in result and 'rectanglelabels' in result['value']:
                                labels = result['value']['rectanglelabels']
                                result['value']['rectanglelabels'] = [mapping.get(l, l) for l in labels]
        return records

    def convert_coordinates(self, records: List[dict], from_fmt: str, to_fmt: str, image_width: int = 800, image_height: int = 600) -> List[dict]:
        if from_fmt == to_fmt:
            return records

        for record in records:
            annotations = record.get('annotations', [])
            if isinstance(annotations, list):
                for ann in annotations:
                    if 'result' in ann and isinstance(ann['result'], list):
                        for result in ann['result']:
                            if 'value' in result and 'x' in result['value'] and 'y' in result['value']:
                                x = result['value']['x']
                                y = result['value']['y']
                                width = result['value'].get('width', 0)
                                height = result['value'].get('height', 0)

                                if from_fmt == "yolo" and to_fmt in ("coco", "voc", "normalized"):
                                    x = x * image_width / 100
                                    y = y * image_height / 100
                                    width = width * image_width / 100
                                    height = height * image_height / 100
                                elif from_fmt == "coco" and to_fmt == "yolo":
                                    x = x / image_width * 100
                                    y = y / image_height * 100
                                    width = width / image_width * 100
                                    height = height / image_height * 100
                                elif from_fmt == "coco" and to_fmt == "voc":
                                    x_max = x + width
                                    y_max = y + height
                                    x, y = x, y
                                    x_max, y_max = x_max, y_max
                                    width = x_max - x
                                    height = y_max - y

                                result['value']['x'] = x
                                result['value']['y'] = y
                                result['value']['width'] = width
                                result['value']['height'] = height

        return records

    def score_quality(self, records: List[dict]) -> List[dict]:
        for record in records:
            score = 100.0
            issues = []

            if not record.get('annotations'):
                score -= 30
                issues.append('no_annotations')

            if record.get('annotations') == []:
                score -= 20
                issues.append('empty_annotations')

            annotations = record.get('annotations', [])
            if isinstance(annotations, list) and len(annotations) > 1:
                score -= 10 * (len(annotations) - 1)
                issues.append('multiple_annotations')

            record['quality_score'] = max(0, score)
            record['quality_issues'] = issues

        return records

    def batch_update(self, records: List[dict], updates: Dict[str, Any]) -> List[dict]:
        for record in records:
            for key, value in updates.items():
                if key.startswith('data.'):
                    data_key = key[5:]
                    if 'data' not in record:
                        record['data'] = {}
                    record['data'][data_key] = value
                else:
                    record[key] = value
        return records

    async def apply_cleaning(self, file_ids: List[str], operations: List[Dict[str, Any]]) -> Dict[str, Any]:
        records = await self.get_records_from_files(file_ids)
        original_count = len(records)

        stats = {
            'removed_duplicates': 0,
            'filled_missing': 0,
            'removed_invalid': 0
        }

        for op in operations:
            op_type = op.get('type')
            config = op.get('config', {})

            if op_type == 'duplicate_remove':
                keep = config.get('keep', 'first')
                before_count = len(records)
                records = self.remove_duplicates(records, keep)
                stats['removed_duplicates'] = before_count - len(records)

            elif op_type == 'missing_fill':
                strategy = config.get('strategy', 'fill_empty')
                records, filled = self.handle_missing_values(records, strategy)
                stats['filled_missing'] = filled

            elif op_type == 'missing_delete':
                records, _ = self.handle_missing_values(records, 'delete')

            elif op_type == 'invalid_filter':
                before = len(records)
                records = self.filter_invalid(records)
                stats['removed_invalid'] = before - len(records)

            elif op_type == 'date_normalize':
                field = config.get('field', 'created_at')
                fmt = config.get('format', '%Y-%m-%dT%H:%M:%SZ')
                records = self.normalize_dates(records, field, fmt)

            elif op_type == 'label_normalize':
                mapping = config.get('mapping', {})
                records = self.normalize_labels(records, mapping)

            elif op_type == 'coordinate_convert':
                from_fmt = config.get('from', 'yolo')
                to_fmt = config.get('to', 'coco')
                width = config.get('image_width', 800)
                height = config.get('image_height', 600)
                records = self.convert_coordinates(records, from_fmt, to_fmt, width, height)

            elif op_type == 'quality_score':
                records = self.score_quality(records)

            elif op_type == 'batch_update':
                records = self.batch_update(records, config)

        cleaned_content = json.dumps(records, ensure_ascii=False, indent=2).encode('utf-8')
        file_info = await self.file_service.storage.save_file('cleaned_data.json', cleaned_content)

        return {
            'original_count': original_count,
            'cleaned_count': len(records),
            **stats,
            'cleaned_file_id': file_info['id']
        }


cleaning_service = CleaningService()


def get_cleaning_service() -> CleaningService:
    return cleaning_service
