"""
Temp Cleaner Module — Windows
Scans and removes temporary files to free disk space.
Covers: W-06
"""
import os
import shutil
from src.core.scanner import BaseModule, ScanResult, FixResult
from src.utils.logger import logger

TEMP_PATHS = [
    os.environ.get("TEMP", ""),
    os.environ.get("TMP", ""),
    r"C:\Windows\Temp",
    r"C:\Windows\Prefetch",
    os.path.join(os.environ.get("LOCALAPPDATA", ""), "Temp"),
    os.path.join(os.environ.get("LOCALAPPDATA", ""), r"Microsoft\Windows\INetCache"),
]


def _dir_size(path: str) -> int:
    total = 0
    try:
        for entry in os.scandir(path):
            try:
                total += entry.stat().st_size if entry.is_file(follow_symlinks=False) else _dir_size(entry.path)
            except (PermissionError, OSError):
                pass
    except (PermissionError, OSError):
        pass
    return total


class TempCleanerModule(BaseModule):
    name = "temp_cleaner"
    platform = "windows"

    def scan(self) -> list[ScanResult]:
        results = []
        for path in TEMP_PATHS:
            if not path or not os.path.isdir(path):
                continue
            size = _dir_size(path)
            results.append(ScanResult(
                name=path,
                status="active" if size > 0 else "disabled",
                description=f"Temporary files: {size / 1024 / 1024:.1f} MB",
                impact="medium",
                details={"size_bytes": size},
            ))
        return results

    def fix(self, dry_run: bool = False) -> list[FixResult]:
        results = []
        for path in TEMP_PATHS:
            if not path or not os.path.isdir(path):
                continue
            deleted, skipped, freed = 0, 0, 0
            for entry in os.scandir(path):
                try:
                    size = entry.stat().st_size
                    if not dry_run:
                        if entry.is_dir():
                            shutil.rmtree(entry.path, ignore_errors=True)
                        else:
                            os.remove(entry.path)
                    freed += size
                    deleted += 1
                except (PermissionError, OSError):
                    skipped += 1
            msg = f"{'[DRY] ' if dry_run else ''}Deleted {deleted}, skipped {skipped}, freed {freed/1024/1024:.1f} MB"
            logger.info(f"[temp_cleaner] {path}: {msg}")
            results.append(FixResult(name=path, success=True, message=msg))
        return results

    def restore(self, snapshot: dict) -> bool:
        return True  # Temp files — nothing to restore
