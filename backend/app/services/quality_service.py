from typing import List, Dict, Any
from collections import defaultdict

from app.services.file_service import get_file_service
from app.models.quality import (
    QualityReport, DataOverview, QualityStats,
    AnnotatorStat, LabelStat, DataIssue
)


class QualityService:
    def __init__(self):
        self.file_service = get_file_service()

    async def get_records(self, file_ids: List[str]) -> List[Dict[str, Any]]:
        all_records = []
        for file_id in file_ids:
            records = await self.file_service.get_parsed_data(file_id)
            if records:
                for record in records:
                    record['_source_file'] = file_id
                all_records.extend(records)
        return all_records

    async def generate_report(self, file_ids: List[str]) -> QualityReport:
        records = await self.get_records(file_ids)

        overview = self.calculate_overview(records, len(file_ids))
        quality_stats = self.calculate_quality_stats(records)
        annotator_stats = self.calculate_annotator_stats(records)
        label_distribution = self.calculate_label_distribution(records)
        issues = self.detect_issues(records)

        return QualityReport(
            overview=overview,
            quality_stats=quality_stats,
            annotator_stats=annotator_stats,
            label_distribution=label_distribution,
            issues=issues
        )

    def calculate_overview(self, records: List[dict], file_count: int) -> DataOverview:
        total_tasks = len(records)
        total_annotations = 0
        total_predictions = 0
        annotators = set()
        labels = set()

        for record in records:
            annotations = record.get('annotations', [])
            total_annotations += len(annotations)

            predictions = record.get('predictions', [])
            total_predictions += len(predictions)

            if 'completed_by' in record and record['completed_by']:
                annotators.add(record['completed_by'])

            for ann in annotations:
                if 'result' in ann:
                    for res in ann['result']:
                        if 'value' in res:
                            value = res['value']
                            if 'choices' in value:
                                labels.update(value['choices'])
                            if 'rectanglelabels' in value:
                                labels.update(value['rectanglelabels'])

        return DataOverview(
            total_tasks=total_tasks,
            total_annotations=total_annotations,
            total_predictions=total_predictions,
            annotator_count=len(annotators),
            label_count=len(labels),
            file_count=file_count
        )

    def calculate_quality_stats(self, records: List[dict]) -> QualityStats:
        total = len(records)
        if total == 0:
            return QualityStats(
                missing_value_ratio=0,
                duplicate_ratio=0,
                invalid_annotation_ratio=0,
                average_quality_score=100.0,
                total_missing_values=0,
                total_duplicates=0
            )

        missing_count = 0
        duplicate_count = 0
        invalid_count = 0
        quality_scores = []

        for record in records:
            if not record.get('annotations'):
                missing_count += 1

            for ann in record.get('annotations', []):
                if not ann.get('result'):
                    invalid_count += 1

            quality_scores.append(record.get('quality_score', 100))

        seen_keys = {}
        for record in records:
            key = str(record.get('task_id')) + str(record.get('data_image', ''))
            if key in seen_keys:
                duplicate_count += 1
            else:
                seen_keys[key] = True

        return QualityStats(
            missing_value_ratio=missing_count / total,
            duplicate_ratio=duplicate_count / total,
            invalid_annotation_ratio=invalid_count / max(1, total),
            average_quality_score=sum(quality_scores) / len(quality_scores) if quality_scores else 100.0,
            total_missing_values=missing_count,
            total_duplicates=duplicate_count
        )

    def calculate_annotator_stats(self, records: List[dict]) -> List[AnnotatorStat]:
        annotator_data = defaultdict(lambda: {'count': 0, 'scores': [], 'labels': defaultdict(int)})

        for record in records:
            annotator_id = record.get('completed_by')
            if annotator_id is None:
                continue

            annotator_data[annotator_id]['count'] += 1
            annotator_data[annotator_id]['scores'].append(record.get('quality_score', 100))

            for ann in record.get('annotations', []):
                if 'result' in ann:
                    for res in ann['result']:
                        if 'value' in res:
                            value = res['value']
                            if 'choices' in value:
                                for label in value['choices']:
                                    annotator_data[annotator_id]['labels'][label] += 1
                            if 'rectanglelabels' in value:
                                for label in value['rectanglelabels']:
                                    annotator_data[annotator_id]['labels'][label] += 1

        stats = []
        for annotator_id, data in annotator_data.items():
            avg_score = sum(data['scores']) / len(data['scores']) if data['scores'] else 100.0
            stats.append(AnnotatorStat(
                annotator_id=annotator_id,
                annotation_count=data['count'],
                quality_score=round(avg_score, 2),
                label_counts=dict(data['labels'])
            ))

        return sorted(stats, key=lambda x: x.annotation_count, reverse=True)

    def calculate_label_distribution(self, records: List[dict]) -> List[LabelStat]:
        label_counts = defaultdict(int)
        total_annotations = 0

        for record in records:
            for ann in record.get('annotations', []):
                if 'result' in ann:
                    total_annotations += 1
                    for res in ann['result']:
                        if 'value' in res:
                            value = res['value']
                            if 'choices' in value:
                                for label in value['choices']:
                                    label_counts[label] += 1
                            if 'rectanglelabels' in value:
                                for label in value['rectanglelabels']:
                                    label_counts[label] += 1

        distribution = []
        for label, count in label_counts.items():
            percentage = (count / total_annotations * 100) if total_annotations > 0 else 0
            distribution.append(LabelStat(
                label=label,
                count=count,
                percentage=round(percentage, 2)
            ))

        return sorted(distribution, key=lambda x: x.count, reverse=True)

    def detect_issues(self, records: List[dict]) -> List[DataIssue]:
        issues = []

        for idx, record in enumerate(records):
            task_id = record.get('task_id') or record.get('id') or str(idx)

            if not record.get('annotations'):
                issues.append(DataIssue(
                    issue_type='missing_annotations',
                    task_id=str(task_id),
                    description='任务没有标注',
                    severity='high'
                ))
                continue

            annotations = record.get('annotations', [])
            for ann in annotations:
                if not ann.get('result'):
                    issues.append(DataIssue(
                        issue_type='empty_annotation',
                        task_id=str(task_id),
                        description='标注结果为空',
                        severity='medium'
                    ))

            for ann in annotations:
                if 'result' in ann:
                    for res in ann['result']:
                        if 'value' in res:
                            value = res['value']
                            if 'rectanglelabels' in value:
                                bbox = value.get('width', 0) * value.get('height', 0)
                                if bbox < 100:
                                    issues.append(DataIssue(
                                        issue_type='small_bbox',
                                        task_id=str(task_id),
                                        description=f'标注框过小 (面积: {bbox})',
                                        severity='low'
                                    ))

        return issues


quality_service = QualityService()


def get_quality_service() -> QualityService:
    return quality_service
