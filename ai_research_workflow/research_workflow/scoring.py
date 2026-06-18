from __future__ import annotations

from .models import Metric, OpportunityResult


def _value(metrics: list[Metric], name: str) -> float | None:
    metric = next((row for row in metrics if row.metric_name == name and row.value is not None), None)
    return metric.value if metric else None


def score_opportunity(company: str, metrics: list[Metric]) -> OpportunityResult:
    revenue = _value(metrics, "Revenue")
    gross = _value(metrics, "GrossProfit")
    net_income = _value(metrics, "NetIncome")
    ocf = _value(metrics, "OperatingCashFlow")
    capex = _value(metrics, "CAPEX")
    rd = _value(metrics, "R&D")

    quality = 50.0
    evidence_ids = [row.evidence_id for row in metrics[:8]]
    if revenue and gross:
        quality += min(max((gross / revenue) * 30, -20), 25)
    if revenue and net_income:
        quality += min(max((net_income / revenue) * 20, -20), 20)
    if revenue and ocf and capex is not None:
        fcf_margin = (ocf - abs(capex)) / revenue
        quality += min(max(fcf_margin * 25, -20), 20)
    if revenue and rd:
        quality += min(max((rd / revenue) * 15, 0), 10)

    quality = max(0.0, min(100.0, quality))
    valuation = 50.0
    opportunity = round(quality * 0.65 + valuation * 0.35, 1)
    priority = "High" if opportunity >= 75 else "Medium" if opportunity >= 55 else "Low"
    thesis = (
        f"{company} 的机会评分主要来自财务质量和研发强度；估值侧尚未接入市场价格和可比公司，"
        "因此当前结论应作为研究优先级排序，而不是买卖建议。"
    )
    return OpportunityResult(
        quality_score=round(quality, 1),
        valuation_score=valuation,
        opportunity_score=opportunity,
        priority=priority,
        thesis=thesis,
        evidence_ids=evidence_ids,
    )
