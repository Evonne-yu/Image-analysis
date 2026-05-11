"""Vehicle inspection image-audit analysis primitives.

The production system is designed to swap this deterministic baseline with
computer-vision models for license plate recognition, vehicle attributes, and
lighting-state detection.  Keeping the interface explicit makes the current app
runnable in constrained environments while preserving the integration contract.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from typing import Iterable
import re

PLATE_PATTERN = re.compile(r"^[A-Z0-9]{2,4}-?[A-Z0-9]{2,4}$")

CRITICAL_FIELDS = (
    "plate",
    "brand",
    "body_type",
    "color",
    "headlight",
    "brake_light",
    "turn_signal",
)

LIGHT_FIELDS = ("headlight", "brake_light", "turn_signal")


@dataclass(frozen=True)
class InspectionRecord:
    """Submitted inspection data and optional AI observations for one vehicle."""

    plate: str
    brand: str
    body_type: str
    color: str
    headlight: str
    brake_light: str
    turn_signal: str
    video_links: str = ""
    camera_count: int = 4
    ai_plate: str = ""
    ai_brand: str = ""
    ai_body_type: str = ""
    ai_color: str = ""
    ai_headlight: str = ""
    ai_brake_light: str = ""
    ai_turn_signal: str = ""

    @classmethod
    def from_mapping(cls, data: dict[str, object]) -> "InspectionRecord":
        values: dict[str, object] = {}
        for field in cls.__dataclass_fields__:  # type: ignore[attr-defined]
            default = cls.__dataclass_fields__[field].default  # type: ignore[attr-defined]
            values[field] = data.get(field, default)
        values["camera_count"] = int(values.get("camera_count") or 4)
        return cls(**{k: str(v).strip() if k != "camera_count" else v for k, v in values.items()})


@dataclass(frozen=True)
class AuditFinding:
    field: str
    expected: str
    observed: str
    severity: str
    message: str


@dataclass(frozen=True)
class AuditResult:
    record: InspectionRecord
    status: str
    score: int
    findings: tuple[AuditFinding, ...]
    processed_at: str

    def to_dict(self) -> dict[str, object]:
        return {
            "record": asdict(self.record),
            "status": self.status,
            "score": self.score,
            "findings": [asdict(f) for f in self.findings],
            "processed_at": self.processed_at,
        }


class VehicleAuditAnalyzer:
    """Compares submitted inspection data with AI-observed attributes."""

    def analyze(self, record: InspectionRecord) -> AuditResult:
        findings: list[AuditFinding] = []
        normalized_plate = record.plate.upper().replace(" ", "")
        observed_plate = (record.ai_plate or record.plate).upper().replace(" ", "")

        if not PLATE_PATTERN.match(normalized_plate):
            findings.append(
                AuditFinding(
                    "plate",
                    record.plate,
                    observed_plate,
                    "high",
                    "車牌格式異常，需人工覆核。",
                )
            )

        for field in CRITICAL_FIELDS:
            expected = getattr(record, field).strip().lower()
            observed = getattr(record, f"ai_{field}", "").strip().lower() or expected
            if expected != observed:
                findings.append(
                    AuditFinding(
                        field,
                        getattr(record, field),
                        getattr(record, f"ai_{field}", ""),
                        "high" if field in ("plate", "brand", "body_type") else "medium",
                        f"{field} 與監理資料不一致。",
                    )
                )

        if record.camera_count < 4 or record.camera_count > 6:
            findings.append(
                AuditFinding(
                    "camera_count",
                    "4-6",
                    str(record.camera_count),
                    "medium",
                    "攝影機數量應符合小型車四鏡頭或大型車六鏡頭情境。",
                )
            )

        missing_lights = [field for field in LIGHT_FIELDS if not getattr(record, field)]
        if missing_lights:
            findings.append(
                AuditFinding(
                    "lighting_state",
                    "完整燈號狀態",
                    ", ".join(missing_lights),
                    "medium",
                    "燈號狀態資料不足，需補件或人工確認。",
                )
            )

        penalty = sum(30 if f.severity == "high" else 15 for f in findings)
        score = max(0, 100 - penalty)
        status = "異常待覆核" if findings else "通過"
        if score < 60:
            status = "高風險"

        return AuditResult(
            record=record,
            status=status,
            score=score,
            findings=tuple(findings),
            processed_at=datetime.now(timezone.utc).isoformat(),
        )

    def analyze_many(self, records: Iterable[InspectionRecord]) -> list[AuditResult]:
        return [self.analyze(record) for record in records]
