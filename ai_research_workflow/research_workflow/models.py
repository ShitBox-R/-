from __future__ import annotations

from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class RawSource:
    source_id: str
    source_type: str
    company: str
    ticker: str
    industry: str
    path: str
    url: str
    collected_at: str
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class ProcessedDocument:
    document_id: str
    source_id: str
    clean_text_path: str
    word_count: int
    summary: str


@dataclass
class Evidence:
    evidence_id: str
    source_id: str
    claim: str
    quote: str
    source_type: str
    confidence: float
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class Entity:
    entity_id: str
    entity_type: str
    name: str
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class Relationship:
    relationship_id: str
    source_entity: str
    relation_type: str
    target_entity: str
    evidence_ids: list[str]
    confidence: float


@dataclass
class Metric:
    metric_id: str
    company: str
    ticker: str
    metric_name: str
    value: float | None
    unit: str
    fiscal_year: int | None
    source_id: str
    evidence_id: str


@dataclass
class AnalysisResult:
    topic: str
    conclusion: str
    basis: list[str]
    evidence_ids: list[str]
    confidence: float
    inference: bool = False


@dataclass
class ValuationResult:
    method: str
    conclusion: str
    evidence_ids: list[str]
    confidence: float


@dataclass
class OpportunityResult:
    quality_score: float
    valuation_score: float
    opportunity_score: float
    priority: str
    thesis: str
    evidence_ids: list[str]


@dataclass
class WorkflowResult:
    company: str
    ticker: str
    raw_source_count: int
    evidence_count: int
    metric_count: int
    relationship_count: int
    opportunity_score: float
    report_path: Path
    database_path: Path

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["report_path"] = str(self.report_path)
        data["database_path"] = str(self.database_path)
        return data
