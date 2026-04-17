from src.utils.platform import get_platform
from src.utils.logger import logger
from src.core import backup
from src.core.scanner import BaseModule, ScanResult, FixResult


class Engine:
    """Orchestrates all modules — scan, fix, restore."""

    def __init__(self, platform: str = None):
        self.platform = platform or get_platform()
        self.modules: list[BaseModule] = []
        self._load_modules()

    def _load_modules(self):
        if self.platform == "windows":
            from src.modules.windows.telemetry import TelemetryModule
            from src.modules.windows.temp_cleaner import TempCleanerModule
            from src.modules.windows.disk_analyzer import DiskAnalyzerModule
            from src.modules.windows.startup import StartupModule
            from src.modules.windows.services import ServicesModule
            from src.modules.windows.security import SecurityModule
            self.modules = [
                TelemetryModule(),
                TempCleanerModule(),
                DiskAnalyzerModule(),
                StartupModule(),
                ServicesModule(),
                SecurityModule(),
            ]
        else:
            from src.modules.linux.temp_cleaner import TempCleanerModule
            from src.modules.linux.log_cleaner import LogCleanerModule
            from src.modules.linux.packages import PackagesModule
            from src.modules.linux.performance import PerformanceModule
            from src.modules.linux.security import SecurityModule
            self.modules = [
                TempCleanerModule(),
                LogCleanerModule(),
                PackagesModule(),
                PerformanceModule(),
                SecurityModule(),
            ]

    def scan(self) -> dict[str, list[ScanResult]]:
        results = {}
        for module in self.modules:
            logger.info(f"Scanning: {module.name}")
            results[module.name] = module.scan()
        return results

    def fix(self, module_names: list[str] = None, dry_run: bool = False) -> dict[str, list[FixResult]]:
        targets = [m for m in self.modules if not module_names or m.name in module_names]
        snapshot = {"platform": self.platform, "modules": [m.name for m in targets]}
        if not dry_run:
            backup.save(snapshot)
        results = {}
        for module in targets:
            logger.info(f"{'[DRY RUN] ' if dry_run else ''}Fixing: {module.name}")
            results[module.name] = module.fix(dry_run=dry_run)
        return results

    def restore(self, snapshot_path: str = None):
        path = snapshot_path or backup.list_snapshots()[0]
        data = backup.load(path)
        logger.info(f"Restoring from: {path}")
        for module in self.modules:
            if module.name in data.get("modules", []):
                module.restore(data)
