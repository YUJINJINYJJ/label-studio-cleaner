from typing import List, Dict, Any
import json
import csv
import io

from app.services.file_service import get_file_service
from app.models.export import ExportRequest, ExportResult


class ExportService:
    def __init__(self):
        self.file_service = get_file_service()

    async def get_records(self, file_ids: List[str]) -> List[Dict[str, Any]]:
        all_records = []
        for file_id in file_ids:
            records = await self.file_service.get_parsed_data(file_id)
            if records:
                all_records.extend(records)
        return all_records

    async def export(self, request: ExportRequest) -> ExportResult:
        records = await self.get_records(request.file_ids)

        if request.format == 'labelstudio_json':
            content = self.to_labelstudio_json(records, request.options)
            filename = 'export_labelstudio.json'
        elif request.format == 'csv':
            content = self.to_csv(records, request.options)
            filename = 'export_data.csv'
        elif request.format == 'coco_json':
            content = self.to_coco_json(records, request.options)
            filename = 'export_coco.json'
        else:
            content = self.to_labelstudio_json(records, request.options)
            filename = 'export.json'

        file_info = await self.file_service.storage.save_file(filename, content)

        return ExportResult(
            export_file_id=file_info['id'],
            filename=filename,
            format=request.format,
            record_count=len(records),
            size=len(content)
        )

    def to_labelstudio_json(self, records: List[dict], options) -> bytes:
        tasks = []
        for record in records:
            task = {
                'id': record.get('task_id'),
                'data': record.get('data', {}),
            }

            if options.include_predictions and 'predictions' in record:
                task['predictions'] = record['predictions']

            if 'annotations' in record:
                task['annotations'] = record['annotations']

            if options.include_metadata:
                task['completed_by'] = record.get('completed_by')
                task['created_at'] = record.get('created_at')

            tasks.append(task)

        return json.dumps(tasks, ensure_ascii=False, indent=2).encode('utf-8')

    def to_csv(self, records: List[dict], options) -> bytes:
        if not records:
            return b""

        all_keys = set()
        for record in records:
            all_keys.update(record.keys())

        fieldnames = sorted(list(all_keys))

        output = io.StringIO()
        writer = csv.DictWriter(output, fieldnames=fieldnames, extrasaction='ignore')
        writer.writeheader()

        for record in records:
            row = {}
            for key in fieldnames:
                value = record.get(key)
                if isinstance(value, (dict, list)):
                    row[key] = json.dumps(value, ensure_ascii=False)
                else:
                    row[key] = value
            writer.writerow(row)

        return output.getvalue().encode('utf-8')

    def to_coco_json(self, records: List[dict], options) -> bytes:
        coco = {
            "info": {
                "description": "Label Studio Export",
                "version": "1.0",
            },
            "licenses": [],
            "images": [],
            "annotations": [],
            "categories": []
        }

        category_map = {}
        category_id = 1
        annotation_id = 1

        for idx, record in enumerate(records):
            image_id = idx + 1

            image_info = {
                "id": image_id,
                "file_name": record.get('data_filename', record.get('data_image', f'image_{image_id}.jpg')),
                "width": record.get('original_width', 800),
                "height": record.get('original_height', 600)
            }
            coco["images"].append(image_info)

            if 'annotations' in record:
                for ann in record['annotations']:
                    if 'result' in ann:
                        for res in ann['result']:
                            if 'value' in res and 'rectanglelabels' in res['value']:
                                labels = res['value']['rectanglelabels']
                                bbox = [
                                    res['value'].get('x', 0),
                                    res['value'].get('y', 0),
                                    res['value'].get('width', 0),
                                    res['value'].get('height', 0)
                                ]

                                for label in labels:
                                    if label not in category_map:
                                        category_map[label] = category_id
                                        coco["categories"].append({
                                            "id": category_id,
                                            "name": label,
                                            "supercategory": ""
                                        })
                                        category_id += 1

                                    cat_id = category_map[label]
                                    area = bbox[2] * bbox[3]

                                    coco["annotations"].append({
                                        "id": annotation_id,
                                        "image_id": image_id,
                                        "category_id": cat_id,
                                        "bbox": bbox,
                                        "area": area,
                                        "iscrowd": 0
                                    })
                                    annotation_id += 1

        return json.dumps(coco, ensure_ascii=False, indent=2).encode('utf-8')

    def get_available_formats(self) -> List[Dict[str, str]]:
        return [
            {
                "format": "labelstudio_json",
                "label": "Label Studio JSON",
                "description": "导出为 Label Studio 原生 JSON 格式，可直接导入 Label Studio",
                "extension": "json"
            },
            {
                "format": "csv",
                "label": "CSV",
                "description": "导出为逗号分隔值格式",
                "extension": "csv"
            },
            {
                "format": "coco_json",
                "label": "COCO JSON",
                "description": "导出为 COCO 目标检测格式",
                "extension": "json"
            }
        ]


export_service = ExportService()


def get_export_service() -> ExportService:
    return export_service
