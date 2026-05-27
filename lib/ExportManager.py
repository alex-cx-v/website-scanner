from datetime import datetime
from pathlib import Path
import json
import re

from lib.Config import EXPORT_PATH


class ExportManager:
    """Handles exporting data structures into file formats."""

    @staticmethod
    def _safe_name(url: str) -> str:
        """Sanitizes strings to create safe filenames."""
        return re.sub(r"[^a-zA-Z0-9_-]", "_", url)[:60]

    @staticmethod
    def _base_dir(file_type: str):
        """Ensures destination directories exist and returns the path."""
        path = Path(EXPORT_PATH) / file_type
        path.mkdir(parents=True, exist_ok=True)
        return path

    @staticmethod
    def export_json(data: dict, url: str):
        """Saves target scan reports as formatted JSON files."""
        base = ExportManager._base_dir("json")
        filename = (
            f"{ExportManager._safe_name(url)}_"
            f"{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        )
        path = base / filename

        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return str(path)

    @staticmethod
    def export_txt(data: dict, url: str):
        """Saves raw data dumps as human-readable TXT files."""
        base = ExportManager._base_dir("txt")
        filename = (
            f"{ExportManager._safe_name(url)}_"
            f"{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        )
        path = base / filename

        with open(path, "w", encoding="utf-8") as f:
            f.write(json.dumps(data, indent=2, ensure_ascii=False))
        return str(path)