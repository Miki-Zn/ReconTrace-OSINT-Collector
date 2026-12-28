from dataclasses import dataclass, field
from enum import StrEnum


class Status(StrEnum):
    SUCCESS = "SUCCESS"
    PARTIAL = "PARTIAL"
    ERROR = "ERROR"
    SKIPPED = "SKIPPED"


@dataclass
class CollectorResult:
    name: str
    status: Status
    detail: str
    data: dict = field(default_factory=dict)
    observations: list[str] = field(default_factory=list)


@dataclass
class Dossier:
    subject: str
    started_utc: str
    results: list[CollectorResult]
    status: Status
    policy: dict
    scope: str = "SYNTHETIC / OFFLINE"
    schema: str = "recontrace.training.v1.1"
