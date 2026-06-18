from __future__ import annotations

from .models import Entity, Evidence, Relationship
from .utils import stable_id


def build_relationships(company: str, industry: str, evidence: list[Evidence]) -> tuple[list[Entity], list[Relationship]]:
    evidence_ids = [row.evidence_id for row in evidence[:3]]
    company_id = stable_id("entity", "company", company)
    industry_id = stable_id("entity", "industry", industry)
    country_id = stable_id("entity", "country", "United States")
    upstream_id = stable_id("entity", "industry", f"{industry} upstream supply chain")
    downstream_id = stable_id("entity", "industry", f"{industry} downstream customers")

    entities = [
        Entity(upstream_id, "Industry", f"{industry} upstream supply chain"),
        Entity(downstream_id, "Industry", f"{industry} downstream customers"),
    ]
    relationships = [
        Relationship(
            relationship_id=stable_id("rel", company_id, "belongs_to", industry_id),
            source_entity=company_id,
            relation_type="belongs_to",
            target_entity=industry_id,
            evidence_ids=evidence_ids,
            confidence=0.75,
        ),
        Relationship(
            relationship_id=stable_id("rel", company_id, "operates_in", country_id),
            source_entity=company_id,
            relation_type="operates_in",
            target_entity=country_id,
            evidence_ids=evidence_ids,
            confidence=0.65,
        ),
        Relationship(
            relationship_id=stable_id("rel", company_id, "depends_on", upstream_id),
            source_entity=company_id,
            relation_type="depends_on",
            target_entity=upstream_id,
            evidence_ids=evidence_ids,
            confidence=0.55,
        ),
        Relationship(
            relationship_id=stable_id("rel", company_id, "sells_to", downstream_id),
            source_entity=company_id,
            relation_type="sells_to",
            target_entity=downstream_id,
            evidence_ids=evidence_ids,
            confidence=0.55,
        ),
    ]
    return entities, relationships
