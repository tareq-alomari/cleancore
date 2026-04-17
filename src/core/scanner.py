from dataclasses import dataclass, field
from typing import Any


@dataclass
class ScanResult:
    name: str
    status: str        # "active" | "disabled" | "partial"
    description: str
    impact: str        # "high" | "medium" | "low"
    fixable: bool = True
    details: dict = field(default_factory=dict)


@dataclass
class FixResult:
    name: str
    success: bool
    message: str
    requires_restart: bool = False


class BaseModule:
    """Base class for all optimizer modules."""

    name: str = "base"
    platform: str = "all"   # "windows" | "linux" | "all"

    def scan(self) -> list[ScanResult]:
        raise NotImplementedError

    def fix(self, dry_run: bool = False) -> list[FixResult]:
        raise NotImplementedError

    def restore(self, snapshot: dict) -> bool:
        raise NotImplementedError
