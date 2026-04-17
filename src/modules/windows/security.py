"""
Security Audit Module — Windows
Covers: W-16 (SMB), W-17 (RDP), W-18 (AutoRun)
"""
import subprocess
import winreg
from src.core.scanner import BaseModule, ScanResult, FixResult
from src.utils.logger import logger


def _reg_get(hive, path, name, default=None):
    try:
        key = winreg.OpenKey(hive, path)
        val, _ = winreg.QueryValueEx(key, name)
        winreg.CloseKey(key)
        return val
    except OSError:
        return default


class SecurityModule(BaseModule):
    name = "security"
    platform = "windows"

    def scan(self) -> list[ScanResult]:
        results = []

        # W-16: SMB v1
        smb1 = subprocess.run(
            ["powershell", "-Command", "Get-WindowsOptionalFeature -Online -FeatureName SMB1Protocol | Select-Object -ExpandProperty State"],
            capture_output=True, text=True,
        )
        smb1_enabled = "Enabled" in smb1.stdout
        results.append(ScanResult(
            name="SMB v1",
            status="active" if smb1_enabled else "disabled",
            description="SMBv1 is vulnerable to EternalBlue/WannaCry",
            impact="high",
        ))

        # W-17: Remote Desktop
        rdp = _reg_get(
            winreg.HKEY_LOCAL_MACHINE,
            r"SYSTEM\CurrentControlSet\Control\Terminal Server",
            "fDenyTSConnections", 1,
        )
        results.append(ScanResult(
            name="Remote Desktop (RDP)",
            status="active" if rdp == 0 else "disabled",
            description="RDP enabled — potential attack surface",
            impact="high",
        ))

        # W-18: AutoRun
        autorun = _reg_get(
            winreg.HKEY_LOCAL_MACHINE,
            r"SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\Explorer",
            "NoDriveTypeAutoRun", 0,
        )
        results.append(ScanResult(
            name="AutoRun (USB)",
            status="active" if autorun != 255 else "disabled",
            description="AutoRun enabled — malware can auto-execute from USB",
            impact="high",
        ))

        return results

    def fix(self, dry_run: bool = False) -> list[FixResult]:
        results = []

        if not dry_run:
            # Disable SMB v1
            r = subprocess.run(
                ["powershell", "-Command",
                 "Disable-WindowsOptionalFeature -Online -FeatureName SMB1Protocol -NoRestart"],
                capture_output=True, text=True,
            )
            results.append(FixResult("SMB v1", r.returncode == 0, "Disabled SMBv1", requires_restart=True))

            # Disable RDP
            try:
                key = winreg.OpenKey(
                    winreg.HKEY_LOCAL_MACHINE,
                    r"SYSTEM\CurrentControlSet\Control\Terminal Server",
                    0, winreg.KEY_SET_VALUE,
                )
                winreg.SetValueEx(key, "fDenyTSConnections", 0, winreg.REG_DWORD, 1)
                winreg.CloseKey(key)
                results.append(FixResult("Remote Desktop (RDP)", True, "Disabled RDP"))
            except Exception as e:
                results.append(FixResult("Remote Desktop (RDP)", False, str(e)))

            # Disable AutoRun
            try:
                key = winreg.CreateKey(
                    winreg.HKEY_LOCAL_MACHINE,
                    r"SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\Explorer",
                )
                winreg.SetValueEx(key, "NoDriveTypeAutoRun", 0, winreg.REG_DWORD, 255)
                winreg.CloseKey(key)
                results.append(FixResult("AutoRun (USB)", True, "Disabled AutoRun for all drives"))
            except Exception as e:
                results.append(FixResult("AutoRun (USB)", False, str(e)))
        else:
            for name in ["SMB v1", "Remote Desktop (RDP)", "AutoRun (USB)"]:
                results.append(FixResult(name, True, "[DRY] Would disable"))

        logger.info(f"[security] Applied {len(results)} security fixes")
        return results

    def restore(self, snapshot: dict) -> bool:
        return True
