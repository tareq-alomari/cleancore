"""
Disk Analyzer Module — Windows
Analyzes disk usage and identifies large files/folders.
Covers: W-07, W-08, W-09
"""
import os
from src.core.scanner import BaseModule, ScanResult, FixResult

LARGE_FILE_THRESHOLD = 1 * 1024 ** 3  # 1 GB

KNOWN_BLOAT = [
    (r"C:\Windows.old", "Old Windows installation — safe to delete"),
    (r"C:\hiberfil.sys", "Hibernate file — disable hibernation to remove"),
    (r"C:\pagefile.sys", "Page file — can be reduced"),
]


def _dir_size(path: str) -> int:
    total = 0
    try:
        with os.scandir(path) as it:
            for entry in it:
                try:
                    if entry.is_file(follow_symlinks=False):
                        total += entry.stat().st_size
                    elif entry.is_dir(follow_symlinks=False):
                        total += _dir_size(entry.path)
                except (PermissionError, OSError):
                    pass
    except (PermissionError, OSError):
        pass
    return total


class DiskAnalyzerModule(BaseModule):
    name = "disk_analyzer"
    platform = "windows"

    def scan(self) -> list[ScanResult]:
        results = []
        for path, description in KNOWN_BLOAT:
            if not os.path.exists(path):
                continue
            size = _dir_size(path) if os.path.isdir(path) else os.path.getsize(path)
            results.append(ScanResult(
                name=os.path.basename(path),
                status="active",
                description=f"{description} ({size / 1024**3:.1f} GB)",
                impact="high" if size > LARGE_FILE_THRESHOLD else "medium",
                details={"path": path, "size_bytes": size},
            ))
        return results

    def get_top_folders(self, root: str = "C:\\", top: int = 10) -> list[dict]:
        """Return top N folders by size under root."""
        entries = []
        try:
            for entry in os.scandir(root):
                if entry.is_dir(follow_symlinks=False):
                    size = _dir_size(entry.path)
                    entries.append({"path": entry.path, "size": size})
        except (PermissionError, OSError):
            pass
        return sorted(entries, key=lambda x: x["size"], reverse=True)[:top]

    def fix(self, dry_run: bool = False) -> list[FixResult]:
        # Disk analyzer is informational — actual deletion is user-confirmed
        results = self.scan()
        return [FixResult(name=r.name, success=True, message=r.description) for r in results]

    def restore(self, snapshot: dict) -> bool:
        return True
