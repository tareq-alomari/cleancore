"""
Telemetry Module — Windows
Disables Microsoft telemetry services and registry keys.
Covers: W-01
"""
from src.core.scanner import BaseModule, ScanResult, FixResult

TELEMETRY_SERVICES = ["DiagTrack", "dmwappushservice"]

TELEMETRY_REGISTRY = [
    (r"SOFTWARE\Policies\Microsoft\Windows\DataCollection", "AllowTelemetry", 0),
]


class TelemetryModule(BaseModule):
    name = "telemetry"
    platform = "windows"

    def scan(self) -> list[ScanResult]:
        import subprocess
        results = []
        for svc in TELEMETRY_SERVICES:
            out = subprocess.run(
                ["sc", "query", svc], capture_output=True, text=True
            )
            active = "RUNNING" in out.stdout
            results.append(ScanResult(
                name=svc,
                status="active" if active else "disabled",
                description=f"Microsoft telemetry service: {svc}",
                impact="high",
            ))
        return results

    def fix(self, dry_run: bool = False) -> list[FixResult]:
        import subprocess
        results = []
        for svc in TELEMETRY_SERVICES:
            if not dry_run:
                subprocess.run(["sc", "stop", svc], capture_output=True)
                subprocess.run(["sc", "config", svc, "start=", "disabled"], capture_output=True)
            results.append(FixResult(name=svc, success=True, message="Disabled"))

        if not dry_run:
            import winreg
            for key_path, value, data in TELEMETRY_REGISTRY:
                try:
                    key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, key_path,
                                         0, winreg.KEY_SET_VALUE | winreg.KEY_WOW64_64KEY)
                    winreg.SetValueEx(key, value, 0, winreg.REG_DWORD, data)
                    winreg.CloseKey(key)
                except Exception as e:
                    results.append(FixResult(name=value, success=False, message=str(e)))

        return results

    def restore(self, snapshot: dict) -> bool:
        # TODO: restore original service states from snapshot
        return True
