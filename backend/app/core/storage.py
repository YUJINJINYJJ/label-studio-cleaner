import os
import shutil
import uuid
from pathlib import Path
from typing import List, Optional
import aiofiles
from datetime import datetime


class LocalStorage:
    def __init__(self, upload_dir: str = "./uploads"):
        self.upload_dir = Path(upload_dir)
        self.ensure_upload_dir()

    def ensure_upload_dir(self):
        self.upload_dir.mkdir(parents=True, exist_ok=True)

    def generate_file_id(self) -> str:
        return f"{uuid.uuid4().hex}"

    async def save_file(self, filename: str, content: bytes) -> tuple:
        file_id = self.generate_file_id()
        ext = Path(filename).suffix.lower()
        stored_filename = f"{file_id}{ext}"
        file_path = self.upload_dir / stored_filename

        async with aiofiles.open(file_path, 'wb') as f:
            await f.write(content)

        stat = file_path.stat()
        return {
            "id": file_id,
            "original_filename": filename,
            "stored_filename": stored_filename,
            "size": stat.st_size,
            "path": str(file_path),
            "created_at": datetime.now()
        }

    async def delete_file(self, file_id: str) -> bool:
        for file_path in self.upload_dir.iterdir():
            if file_path.stem == file_id or file_path.name.startswith(file_id):
                file_path.unlink()
                return True
        return False

    def list_files(self) -> List[dict]:
        files = []
        for file_path in self.upload_dir.iterdir():
            if file_path.is_file():
                stat = file_path.stat()
                files.append({
                    "id": file_path.stem,
                    "filename": file_path.name,
                    "size": stat.st_size,
                    "created_at": datetime.fromtimestamp(stat.st_ctime)
                })
        return sorted(files, key=lambda x: x["created_at"], reverse=True)

    async def get_file_content(self, file_id: str) -> Optional[bytes]:
        for file_path in self.upload_dir.iterdir():
            if file_path.stem == file_id:
                async with aiofiles.open(file_path, 'rb') as f:
                    return await f.read()
        return None

    def file_exists(self, file_id: str) -> bool:
        for file_path in self.upload_dir.iterdir():
            if file_path.stem == file_id:
                return True
        return False


storage = LocalStorage()


def get_storage() -> LocalStorage:
    return storage
