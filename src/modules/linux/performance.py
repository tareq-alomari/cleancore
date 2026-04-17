"""
Performance Module — Linux
Covers: L-01 (swappiness), L-08 (zombie processes)
"""
import subprocess
from src.core.scanner import BaseModule, ScanResult, FixResult
from src.utils.logger import logger

OPTIMAL_SWAPPINESS = 10


def _read_swappiness() -> int:
    try:
        with open("/proc/sys/vm/swappiness") as f:
            return int(f.read().strip())
    except OSError:
        return -1


def _zombie_count() -> int:
    try:
        r = subprocess.run(["ps", "aux"], capture_output=True, text=True)
        return sum(1 for line in r.stdout.splitlines() if " Z " in line)
    except Exception:
        return 0


class PerformanceModule(BaseModule):
    name = "performance"
    platform = "linux"

    def scan(self) -> list[ScanResult]:
        results = []

        # Swappiness
        current = _read_swappiness()
        if current >= 0:
            results.append(ScanResult(
                name="swappiness",
                status="active" if current > OPTIMAL_SWAPPINESS else "disabled",
                description=f"vm.swappiness = {current} (optimal: {OPTIMAL_SWAPPINESS})",
                impact="medium",
                details={"current": current, "optimal": OPTIMAL_SWAPPINESS},
            ))

        # Zombie processes
        zombies = _zombie_count()
        results.append(ScanResult(
            name="zombie_processes",
            status="active" if zombies > 0 else "disabled",
            description=f"{zombies} zombie process(es) found",
            impact="low" if zombies < 5 else "medium",
            details={"count": zombies},
        ))

        return results

    def fix(self, dry_run: bool = False) -> list[FixResult]:
        results = []

        # Fix swappiness
        current = _read_swappiness()
        if current > OPTIMAL_SWAPPINESS:
            if not dry_run:
                r = subprocess.run(
                    ["sysctl", "-w", f"vm.swappiness={OPTIMAL_SWAPPINESS}"],
                    capture_output=True, text=True,
                )
                # Persist across reboots
                subprocess.run(
                    ["bash", "-c",
                     f"echo 'vm.swappiness={OPTIMAL_SWAPPINESS}' >> /etc/sysctl.d/99-cleancore.conf"],
                    capture_output=True,
                )
                results.append(FixResult(
                    "swappiness", r.returncode == 0,
                    f"Set vm.swappiness from {current} to {OPTIMAL_SWAPPINESS}",
                ))
                logger.info(f"[performance] swappiness: {current} → {OPTIMAL_SWAPPINESS}")
            else:
                results.append(FixResult("swappiness", True,
                                         f"[DRY] Would set swappiness {current} → {OPTIMAL_SWAPPINESS}"))

        return results

    def restore(self, snapshot: dict) -> bool:
        original = snapshot.get("swappiness")
        if original is not None:
            subprocess.run(["sysctl", "-w", f"vm.swappiness={original}"], capture_output=True)
        return True
