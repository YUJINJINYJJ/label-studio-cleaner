from typing import List, Optional, Dict, Any
from datetime import datetime
import json

from app.core.storage import get_storage
from app.services.parser_service import get_parser
from app.models.file import FileInfo, FileUploadResponse, FileListResponse, ParseResult


class FileService:
    def __init__(self):
        self.storage = get_storage()
        self.parser = get_parser()
        self._parsed_cache: Dict[str, tuple] = {}

    async def upload_file(self, filename: str, content: bytes) -> FileUploadResponse:
        file_info = await self.storage.save_file(filename, content)
        return FileUploadResponse(
            id=file_info["id"],
            filename=file_info["original_filename"],
            size=file_info["size"],
            status="uploaded"
        )

    async def parse_file(self, file_id: str) -> Optional[ParseResult]:
        content = await self.storage.get_file_content(file_id)
        if content is None:
            return None

        records, columns = self.parser.parse(content)
        self._parsed_cache[file_id] = (records, columns)

        return ParseResult(
            file_id=file_id,
            total_records=len(records),
            columns=columns,
            sample_data=records[:10]
        )

    async def get_preview(self, file_id: str, limit: int = 10) -> Optional[ParseResult]:
        if file_id in self._parsed_cache:
            records, columns = self._parsed_cache[file_id]
            return ParseResult(
                file_id=file_id,
                total_records=len(records),
                columns=columns,
                sample_data=records[:limit]
            )
        return await self.parse_file(file_id)

    async def get_parsed_data(self, file_id: str) -> Optional[List[Dict[str, Any]]]:
        if file_id in self._parsed_cache:
            return self._parsed_cache[file_id][0]
        content = await self.storage.get_file_content(file_id)
        if content is None:
            return None
        records, _ = self.parser.parse(content)
        self._parsed_cache[file_id] = (records, [])
        return records

    async def delete_file(self, file_id: str) -> bool:
        if file_id in self._parsed_cache:
            del self._parsed_cache[file_id]
        return await self.storage.delete_file(file_id)

    def list_files(self) -> FileListResponse:
        files = self.storage.list_files()
        file_infos = [
            FileInfo(
                id=f["id"],
                filename=f["filename"],
                size=f["size"],
                format=self._get_format(f["filename"]),
                uploaded_at=f["created_at"]
            )
            for f in files
        ]
        return FileListResponse(files=file_infos, total=len(file_infos))

    def _get_format(self, filename: str) -> str:
        ext = filename.lower().split('.')[-1] if '.' in filename else ''
        return ext

    async def merge_files(self, file_ids: List[str], output_filename: str) -> Dict[str, Any]:
        all_records = []
        for file_id in file_ids:
            records = await self.get_parsed_data(file_id)
            if records:
                for record in records:
                    record['_source_file'] = file_id
                all_records.extend(records)

        if not output_filename.endswith('.json'):
            output_filename += '.json'

        merged_content = json.dumps(all_records, ensure_ascii=False, indent=2).encode('utf-8')
        file_info = await self.storage.save_file(output_filename, merged_content)

        return {
            "merged_file_id": file_info["id"],
            "output_filename": file_info["original_filename"],
            "total_records": len(all_records)
        }


file_service = FileService()


def get_file_service() -> FileService:
    return file_service
