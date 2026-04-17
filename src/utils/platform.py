import sys
import platform


def get_platform() -> str:
    """Returns 'windows' or 'linux'."""
    system = platform.system().lower()
    if system == "windows":
        return "windows"
    elif system == "linux":
        return "linux"
    else:
        print(f"Unsupported platform: {system}")
        sys.exit(1)


def is_admin() -> bool:
    """Check if running with admin/root privileges."""
    try:
        if get_platform() == "windows":
            import ctypes
            return ctypes.windll.shell32.IsUserAnAdmin() != 0
        else:
            import os
            return os.geteuid() == 0
    except Exception:
        return False
