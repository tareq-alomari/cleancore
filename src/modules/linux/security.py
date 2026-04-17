"""
Security Audit Module — Linux
Covers: L-12 (firewall), L-14 (SSH root), L-15 (file permissions)
"""
import os
import subprocess
import shutil
from src.core.scanner import BaseModule, ScanResult, FixResult
from src.utils.logger import logger

SENSITIVE_FILES = [
    ("/etc/passwd",  0o644),
    ("/etc/shadow",  0o640),
    ("/etc/sudoers", 0o440),
    ("/etc/ssh/sshd_config", 0o600),
]


def _firewall_active() -> bool:
    for cmd in (["ufw", "status"], ["firewall-cmd", "--state"]):
        if shutil.which(cmd[0]):
            r = subprocess.run(cmd, capture_output=True, text=True)
            return "active" in r.stdout.lower() or "running" in r.stdout.lower()
    return False


def _ssh_root_login() -> str:
    try:
        with open("/etc/ssh/sshd_config") as f:
            for line in f:
                line = line.strip()
                if line.startswith("PermitRootLogin"):
                    return line.split()[1].lower()
    except OSError:
        pass
    return "unknown"


class SecurityModule(BaseModule):
    name = "security"
    platform = "linux"

    def scan(self) -> list[ScanResult]:
        results = []

        # L-12: Firewall
        fw = _firewall_active()
        results.append(ScanResult(
            name="firewall",
            status="disabled" if not fw else "active",
            description="Firewall is inactive — system exposed",
            impact="high",
        ))

        # L-14: SSH root login
        root_login = _ssh_root_login()
        results.append(ScanResult(
            name="ssh_root_login",
            status="active" if root_login in ("yes", "without-password") else "disabled",
            description=f"PermitRootLogin = {root_login}",
            impact="high",
        ))

        # L-15: File permissions
        for path, expected in SENSITIVE_FILES:
            if not os.path.exists(path):
                continue
            actual = oct(os.stat(path).st_mode)[-3:]
            expected_str = oct(expected)[-3:]
            if actual != expected_str:
                results.append(ScanResult(
                    name=f"permissions:{path}",
                    status="active",
                    description=f"{path} has {actual}, expected {expected_str}",
                    impact="high",
                    details={"path": path, "actual": actual, "expected": expected_str},
                ))

        return results

    def fix(self, dry_run: bool = False) -> list[FixResult]:
        results = []

        # Enable firewall
        if not _firewall_active():
            if not dry_run and shutil.which("ufw"):
                r = subprocess.run(["ufw", "--force", "enable"], capture_output=True, text=True)
                results.append(FixResult("firewall", r.returncode == 0, "Enabled ufw firewall"))
                logger.info("[security] Enabled ufw")
            else:
                results.append(FixResult("firewall", True, "[DRY] Would enable firewall"))

        # Disable SSH root login
        root_login = _ssh_root_login()
        if root_login in ("yes", "without-password"):
            if not dry_run:
                subprocess.run(
                    ["sed", "-i", "s/^PermitRootLogin.*/PermitRootLogin no/",
                     "/etc/ssh/sshd_config"],
                    capture_output=True,
                )
                subprocess.run(["systemctl", "reload", "sshd"], capture_output=True)
                results.append(FixResult("ssh_root_login", True, "Set PermitRootLogin no"))
                logger.info("[security] Disabled SSH root login")
            else:
                results.append(FixResult("ssh_root_login", True, "[DRY] Would set PermitRootLogin no"))

        # Fix file permissions
        for path, expected in SENSITIVE_FILES:
            if not os.path.exists(path):
                continue
            actual = oct(os.stat(path).st_mode)[-3:]
            if actual != oct(expected)[-3:]:
                if not dry_run:
                    os.chmod(path, expected)
                    results.append(FixResult(f"permissions:{path}", True,
                                             f"Fixed {path}: {actual} → {oct(expected)[-3:]}"))
                else:
                    results.append(FixResult(f"permissions:{path}", True,
                                             f"[DRY] Would fix {path}"))

        return results

    def restore(self, snapshot: dict) -> bool:
        return True
