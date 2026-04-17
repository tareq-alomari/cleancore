"""
Packages Module — Linux
Covers: L-03 (orphan packages)
"""
import subprocess
import shutil
from src.core.scanner import BaseModule, ScanResult, FixResult
from src.utils.logger import logger


def _pkg_manager() -> str:
    for pm in ("apt", "dnf", "pacman", "zypper"):
        if shutil.which(pm):
            return pm
    return ""


class PackagesModule(BaseModule):
    name = "packages"
    platform = "linux"

    def scan(self) -> list[ScanResult]:
        pm = _pkg_manager()
        if not pm:
            return []

        results = []

        if pm == "apt":
            r = subprocess.run(["apt-get", "--dry-run", "autoremove"],
                               capture_output=True, text=True)
            count = r.stdout.count("Remv ")
            results.append(ScanResult(
                name="orphan_packages",
                status="active" if count > 0 else "disabled",
                description=f"{count} orphan packages can be removed",
                impact="low",
                details={"count": count, "pm": pm},
            ))

            # apt cache size
            r2 = subprocess.run(["du", "-sh", "/var/cache/apt/archives"],
                                capture_output=True, text=True)
            size = r2.stdout.split()[0] if r2.stdout else "?"
            results.append(ScanResult(
                name="apt_cache",
                status="active",
                description=f"APT cache size: {size}",
                impact="low",
            ))

        elif pm == "pacman":
            r = subprocess.run(["pacman", "-Qdtq"], capture_output=True, text=True)
            count = len(r.stdout.strip().splitlines())
            results.append(ScanResult(
                name="orphan_packages",
                status="active" if count > 0 else "disabled",
                description=f"{count} orphan packages",
                impact="low",
                details={"count": count, "pm": pm},
            ))

        return results

    def fix(self, dry_run: bool = False) -> list[FixResult]:
        pm = _pkg_manager()
        results = []

        if pm == "apt":
            if not dry_run:
                r = subprocess.run(["apt-get", "autoremove", "-y"], capture_output=True, text=True)
                results.append(FixResult("orphan_packages", r.returncode == 0, r.stdout[-200:]))
                r2 = subprocess.run(["apt-get", "clean"], capture_output=True, text=True)
                results.append(FixResult("apt_cache", r2.returncode == 0, "Cache cleaned"))
            else:
                results.append(FixResult("orphan_packages", True, "[DRY] Would run apt autoremove"))
                results.append(FixResult("apt_cache", True, "[DRY] Would run apt clean"))

        elif pm == "pacman":
            if not dry_run:
                orphans = subprocess.run(["pacman", "-Qdtq"], capture_output=True, text=True).stdout.strip()
                if orphans:
                    r = subprocess.run(["pacman", "-Rns", "--noconfirm"] + orphans.splitlines(),
                                       capture_output=True, text=True)
                    results.append(FixResult("orphan_packages", r.returncode == 0, "Removed orphans"))
            else:
                results.append(FixResult("orphan_packages", True, "[DRY] Would remove orphans"))

        logger.info(f"[packages] {len(results)} actions")
        return results

    def restore(self, snapshot: dict) -> bool:
        return True  # Can't restore removed packages easily — by design
