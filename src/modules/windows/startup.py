"""
Startup Manager Module — Windows
Covers: W-10
"""
import winreg
from src.core.scanner import BaseModule, ScanResult, FixResult
from src.utils.logger import logger

STARTUP_KEYS = [
    (winreg.HKEY_CURRENT_USER,  r"SOFTWARE\Microsoft\Windows\CurrentVersion\Run"),
    (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Run"),
]

KNOWN_BLOAT = {
    "OneDrive", "Spotify", "Discord", "Teams", "Skype",
    "EpicGamesLauncher", "Steam", "AdobeUpdater",
}


class StartupModule(BaseModule):
    name = "startup"
    platform = "windows"

    def _get_entries(self) -> list[dict]:
        entries = []
        for hive, path in STARTUP_KEYS:
            try:
                key = winreg.OpenKey(hive, path)
                i = 0
                while True:
                    try:
                        name, value, _ = winreg.EnumValue(key, i)
                        entries.append({"hive": hive, "path": path, "name": name, "value": value})
                        i += 1
                    except OSError:
                        break
                winreg.CloseKey(key)
            except OSError:
                pass
        return entries

    def scan(self) -> list[ScanResult]:
        results = []
        for entry in self._get_entries():
            is_bloat = any(b.lower() in entry["name"].lower() for b in KNOWN_BLOAT)
            results.append(ScanResult(
                name=entry["name"],
                status="active" if is_bloat else "disabled",
                description=f"Startup entry: {entry['value'][:60]}",
                impact="medium" if is_bloat else "low",
                details=entry,
            ))
        return results

    def fix(self, dry_run: bool = False) -> list[FixResult]:
        results = []
        for entry in self._get_entries():
            if not any(b.lower() in entry["name"].lower() for b in KNOWN_BLOAT):
                continue
            if not dry_run:
                try:
                    key = winreg.OpenKey(entry["hive"], entry["path"], 0, winreg.KEY_SET_VALUE)
                    winreg.DeleteValue(key, entry["name"])
                    winreg.CloseKey(key)
                    logger.info(f"[startup] Removed: {entry['name']}")
                    results.append(FixResult(name=entry["name"], success=True, message="Removed from startup"))
                except Exception as e:
                    results.append(FixResult(name=entry["name"], success=False, message=str(e)))
            else:
                results.append(FixResult(name=entry["name"], success=True, message="[DRY] Would remove"))
        return results

    def restore(self, snapshot: dict) -> bool:
        for entry in snapshot.get("startup_entries", []):
            try:
                key = winreg.OpenKey(entry["hive"], entry["path"], 0, winreg.KEY_SET_VALUE)
                winreg.SetValueEx(key, entry["name"], 0, winreg.REG_SZ, entry["value"])
                winreg.CloseKey(key)
            except Exception as e:
                logger.error(f"[startup] Restore failed for {entry['name']}: {e}")
        return True
