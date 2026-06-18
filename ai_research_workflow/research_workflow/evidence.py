from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .models import Entity, Evidence, Metric, ProcessedDocument, RawSource
from .utils import money_to_float, read_text, stable_id


METRIC_TAGS = {
    "Revenue": ["Revenues", "SalesRevenueNet"],
    "GrossProfit": ["GrossProfit"],
    "OperatingIncome": ["OperatingIncomeLoss"],
    "NetIncome": ["NetIncomeLoss", "ProfitLoss"],
    "OperatingCashFlow": ["NetCashProvidedByUsedInOperatingActivities"],
    "CAPEX": ["PaymentsToAcquireProductiveAssets", "PaymentsToAcquirePropertyPlantAndEquipment"],
    "R&D": ["ResearchAndDevelopmentExpense"],
    "Inventory": ["InventoryNet"],
    "Assets": ["Assets"],
    "Liabilities": ["Liabilities"],
    "LongTermDebt": ["LongTermDebtCurrent", "LongTermDebtNoncurrent", "LongTermDebt"],
}


def _latest_fy_fact(facts: dict[str, Any], tags: list[str]) -> dict[str, Any] | None:
    us_gaap = facts.get("facts", {}).get("us-gaap", {})
    candidates: list[dict[str, Any]] = []
    for tag in tags:
        units = us_gaap.get(tag, {}).get("units", {})
        for unit, rows in units.items():
            for row in rows:
                if row.get("form") in {"10-K", "10-K/A"} and row.get("fy") and row.get("val") is not None:
                    item = dict(row)
                    item["tag"] = tag
                    item["unit"] = unit
                    candidates.append(item)
    if not candidates:
        return None
    candidates.sort(key=lambda row: (row.get("end", ""), int(row.get("fy") or 0), row.get("filed", "")), reverse=True)
    return candidates[0]


def extract_evidence_and_metrics(
    sources: list[RawSource],
    documents: list[ProcessedDocument],
    company: str,
    ticker: str,
    industry: str,
) -> tuple[list[Evidence], list[Metric], list[Entity]]:
    evidence: list[Evidence] = []
    metrics: list[Metric] = []
    entities = [
        Entity(stable_id("entity", "company", company), "Company", company),
        Entity(stable_id("entity", "industry", industry), "Industry", industry),
        Entity(stable_id("entity", "country", "United States"), "Country", "United States"),
    ]

    source_map = {row.source_id: row for row in sources}
    for doc in documents:
        source = source_map[doc.source_id]
        text = read_text(Path(doc.clean_text_path))
        if source.source_type == "sec_companyfacts":
            data = json.loads(text)
            for name, tags in METRIC_TAGS.items():
                fact = _latest_fy_fact(data, tags)
                if not fact:
                    continue
                claim = f"{company} latest available FY {name} is {fact.get('val')} {fact.get('unit')}."
                quote = f"SEC companyfacts tag={fact.get('tag')} fy={fact.get('fy')} filed={fact.get('filed')} val={fact.get('val')}"
                evidence_id = stable_id("ev", source.source_id, name, fact.get("fy"), fact.get("val"))
                evidence.append(
                    Evidence(
                        evidence_id=evidence_id,
                        source_id=source.source_id,
                        claim=claim,
                        quote=quote,
                        source_type=source.source_type,
                        confidence=0.92,
                        metadata={"tag": fact.get("tag"), "fy": fact.get("fy"), "filed": fact.get("filed")},
                    )
                )
                metrics.append(
                    Metric(
                        metric_id=stable_id("metric", ticker, name, fact.get("fy")),
                        company=company,
                        ticker=ticker.upper(),
                        metric_name=name,
                        value=money_to_float(fact.get("val")),
                        unit=str(fact.get("unit") or "USD"),
                        fiscal_year=int(fact.get("fy")) if fact.get("fy") else None,
                        source_id=source.source_id,
                        evidence_id=evidence_id,
                    )
                )
        else:
            evidence_id = stable_id("ev", source.source_id, "document_scope")
            evidence.append(
                Evidence(
                    evidence_id=evidence_id,
                    source_id=source.source_id,
                    claim=f"{company} research scope includes industry, financial, supply-chain, and valuation analysis.",
                    quote=text[:800],
                    source_type=source.source_type,
                    confidence=0.6,
                    metadata={"document_id": doc.document_id, **source.metadata},
                )
            )
    return evidence, metrics, entities
