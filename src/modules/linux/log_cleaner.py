"""
Log Cleaner Module — Linux
Covers: L-02
"""
import os
import subprocess
from src.core.scanner import BaseModule, ScanResult, FixResult
from src.utils.logger import logger


class LogCleanerModule(BaseModule):
    name = "log_cleaner"
    platform = "linux"

    def scan(self) -> list[ScanResult]:
        results = []
        # journald size
        try:
            out = subprocess.run(
                ["journalctl", "--disk-usage"], capture_output=True, text=True
            )
            results.append(ScanResult(
                name="journald",
                status="active",
                description=out.stdout.strip(),
                impact="medium",
            ))
        except FileNotFoundError:
            pass

        # /var/log size
        log_size = sum(
            os.path.getsize(os.path.join(dp, f))
            for dp, _, files in os.walk("/var/log")
            for f in files
            if os.access(os.path.join(dp, f), os.R_OK)
        )
        results.append(ScanResult(
            name="/var/log",
            status="active" if log_size > 100 * 1024 * 1024 else "disabled",
            description=f"{log_size / 1024**2:.1f} MB of system logs",
            impact="low",
            details={"size_bytes": log_size},
        ))
        return results

    def fix(self, dry_run: bool = False) -> list[FixResult]:
        results = []
        if not dry_run:
            # Vacuum journald to 100MB
            r = subprocess.run(
                ["journalctl", "--vacuum-size=100M"], capture_output=True, text=True
            )
            results.append(FixResult(
                name="journald",
                success=r.returncode == 0,
                message=r.stdout.strip() or r.stderr.strip(),
            ))
        else:
            results.append(FixResult(name="journald", success=True, message="[DRY] Would vacuum to 100MB"))
        return results

    def restore(self, snapshot: dict) -> bool:
        return True
