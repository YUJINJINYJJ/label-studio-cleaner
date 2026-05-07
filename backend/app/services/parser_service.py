import json
import csv
import io
from typing import List, Dict, Any, Optional
from datetime import datetime


class LabelStudioParser:
    @staticmethod
    def detect_format(content: bytes) -> str:
        try:
            text = content.decode('utf-8').strip()
            if text.startswith('[') or text.startswith('{'):
                data = json.loads(text)
                if isinstance(data, list):
                    if len(data) > 0 and isinstance(data[0], dict):
                        if 'data' in data[0] or 'annotations' in data[0]:
                            return 'labelstudio_json'
                        if 'task_id' in data[0] or 'text' in data[0]:
                            return 'labelstudio_json'
                elif isinstance(data, dict):
                    if 'tasks' in data or 'annotations' in data:
                        return 'labelstudio_json'
            if '\t' in text or ',' in text:
                try:
                    dialect = csv.Sniffer().sniff(text[:8192])
                    return 'labelstudio_csv'
                except csv.Error:
                    pass
            return 'unknown'
        except (json.JSONDecodeError, UnicodeDecodeError):
            return 'unknown'

    @staticmethod
    def flatten_nested_json(data: Any, parent_key: str = '', sep: str = '_') -> Dict[str, Any]:
        items = []
        if isinstance(data, dict):
            for k, v in data.items():
                new_key = f"{parent_key}{sep}{k}" if parent_key else k
                if isinstance(v, (dict, list)) and not isinstance(v, str):
                    items.extend(LabelStudioParser.flatten_nested_json(v, new_key, sep).items())
                else:
                    items.append((new_key, v))
        elif isinstance(data, list):
            for i, v in enumerate(data):
                new_key = f"{parent_key}{sep}{i}"
                if isinstance(v, (dict, list)) and not isinstance(v, str):
                    items.extend(LabelStudioParser.flatten_nested_json(v, new_key, sep).items())
                else:
                    items.append((new_key, v))
        else:
            items.append((parent_key, data))
        return dict(items)

    def parse_json(self, content: bytes) -> tuple:
        data = json.loads(content.decode('utf-8'))
        records = []
        columns = set()

        if isinstance(data, dict):
            if 'tasks' in data:
                tasks = data['tasks']
            else:
                tasks = [data]
        elif isinstance(data, list):
            tasks = data
        else:
            return [], []

        for task in tasks:
            if not isinstance(task, dict):
                continue
            flat_data = self.flatten_nested_json(task.get('data', {}), 'data')
            flat_annotations = self.flatten_nested_json(task.get('annotations', []), 'annotation')
            flat_predictions = self.flatten_nested_json(task.get('predictions', []), 'prediction')

            record = {
                'task_id': task.get('id'),
                'data': flat_data,
                'annotations': task.get('annotations', []),
                'predictions': task.get('predictions', []),
                'completed_by': task.get('completed_by'),
                'created_at': task.get('created_at'),
                'updated_at': task.get('updated_at'),
            }
            record.update(flat_data)
            record.update(flat_annotations)
            record.update(flat_predictions)
            records.append(record)

            columns.update(record.keys())

        return records, sorted(list(columns))

    def parse_csv(self, content: bytes) -> tuple:
        text = content.decode('utf-8')
        records = []
        columns = []

        reader = csv.DictReader(io.StringIO(text))
        columns = reader.fieldnames or []

        for row in reader:
            record = {}
            for key, value in row.items():
                try:
                    if value and (value.startswith('{') or value.startswith('[')):
                        record[key] = json.loads(value)
                    else:
                        record[key] = value
                except (json.JSONDecodeError, ValueError):
                    record[key] = value

            if 'id' in record:
                record['task_id'] = record.pop('id')

            records.append(record)

        return records, columns

    def parse(self, content: bytes, format: Optional[str] = None) -> tuple:
        if format is None:
            format = self.detect_format(content)

        if format == 'labelstudio_json':
            return self.parse_json(content)
        elif format == 'labelstudio_csv':
            return self.parse_csv(content)
        else:
            try:
                return self.parse_json(content)
            except (json.JSONDecodeError, UnicodeDecodeError):
                return self.parse_csv(content)


parser = LabelStudioParser()


def get_parser() -> LabelStudioParser:
    return parser
