"""
Services Module — Windows
Covers: W-11, W-14
"""
import subprocess
from src.core.scanner import BaseModule, ScanResult, FixResult
from src.utils.logger import logger

UNNECESSARY_SERVICES = [
    ("XblAuthManager",   "Xbox Live Auth Manager",        "low"),
    ("XblGameSave",      "Xbox Live Game Save",           "low"),
    ("XboxNetApiSvc",    "Xbox Live Networking",          "low"),
    ("MapsBroker",       "Downloaded Maps Manager",       "low"),
    ("RemoteRegistry",   "Remote Registry",               "high"),
    ("Fax",              "Fax Service",                   "low"),
    ("WSearch",          "Windows Search (high CPU)",     "medium"),
    ("SysMain",          "Superfetch (high disk on SSD)", "medium"),
]


def _service_status(name: str) -> str:
    out = subprocess.run(["sc", "query", name], capture_output=True, text=True)
    if "RUNNING" in out.stdout:
        return "running"
    if "STOPPED" in out.stdout:
        return "stopped"
    return "not_found"


class ServicesModule(BaseModule):
    name = "services"
    platform = "windows"

    def scan(self) -> list[ScanResult]:
        results = []
        for svc, desc, impact in UNNECESSARY_SERVICES:
            status = _service_status(svc)
            if status == "not_found":
                continue
            results.append(ScanResult(
                name=svc,
                status="active" if status == "running" else "disabled",
                description=desc,
                impact=impact,
                details={"service": svc, "status": status},
            ))
        return results

    def fix(self, dry_run: bool = False) -> list[FixResult]:
        results = []
        for svc, desc, _ in UNNECESSARY_SERVICES:
            if _service_status(svc) == "not_found":
                continue
            if not dry_run:
                subprocess.run(["sc", "stop", svc], capture_output=True)
                r = subprocess.run(["sc", "config", svc, "start=", "disabled"], capture_output=True)
                success = r.returncode == 0
                logger.info(f"[services] {'Disabled' if success else 'Failed'}: {svc}")
            else:
                success = True
            results.append(FixResult(
                name=svc,
                success=success,
                message=f"{'[DRY] Would disable' if dry_run else ('Disabled' if success else 'Failed')}: {desc}",
            ))
        return results

    def restore(self, snapshot: dict) -> bool:
        for entry in snapshot.get("services", []):
            subprocess.run(
                ["sc", "config", entry["name"], "start=", entry["original_start_type"]],
                capture_output=True,
            )
        return True
