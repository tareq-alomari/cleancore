import json
import os
import hashlib
from datetime import datetime

SNAPSHOTS_DIR = os.path.join(os.path.dirname(__file__), "../../snapshots")
os.makedirs(SNAPSHOTS_DIR, exist_ok=True)
MAX_SNAPSHOTS = 5


def save(data: dict) -> str:
    """Save a snapshot and return its file path."""
    timestamp = datetime.now().strftime("%Y-%m-%d_%H%M%S")
    path = os.path.join(SNAPSHOTS_DIR, f"{timestamp}.json")
    data["timestamp"] = timestamp
    data["checksum"] = _checksum(data)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    _rotate()
    return path


def load(path: str) -> dict:
    """Load and verify a snapshot."""
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    stored = data.pop("checksum", None)
    if stored != _checksum(data):
        raise ValueError("Snapshot checksum mismatch — file may be corrupted.")
    return data


def list_snapshots() -> list[str]:
    files = sorted(
        [os.path.join(SNAPSHOTS_DIR, f) for f in os.listdir(SNAPSHOTS_DIR) if f.endswith(".json")],
        reverse=True,
    )
    return files


def _checksum(data: dict) -> str:
    raw = json.dumps(data, sort_keys=True, ensure_ascii=False).encode()
    return hashlib.sha256(raw).hexdigest()


def _rotate():
    files = list_snapshots()
    for old in files[MAX_SNAPSHOTS:]:
        os.remove(old)
