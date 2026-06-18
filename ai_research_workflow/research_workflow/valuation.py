from __future__ import annotations

from .models import Metric, ValuationResult


def valuation_summary(company: str, metrics: list[Metric]) -> list[ValuationResult]:
    revenue = next((row for row in metrics if row.metric_name == "Revenue" and row.value), None)
    net_income = next((row for row in metrics if row.metric_name == "NetIncome" and row.value), None)
    ocf = next((row for row in metrics if row.metric_name == "OperatingCashFlow" and row.value), None)
    evidence_ids = [row.evidence_id for row in [revenue, net_income, ocf] if row]
    if not revenue or not net_income:
        return [
            ValuationResult(
                method="Relative/DCF",
                conclusion="估值模块缺少市值、股价、股本、净利润或现金流的完整输入，暂不输出目标价。",
                evidence_ids=evidence_ids,
                confidence=0.5,
            )
        ]
    return [
        ValuationResult(
            method="Relative Valuation",
            conclusion=f"{company} 已具备收入和净利润基础数据；下一步需要接入价格、市值和可比公司数据，计算 PE/PS/EV/EBITDA 分位。",
            evidence_ids=evidence_ids,
            confidence=0.62,
        ),
        ValuationResult(
            method="DCF",
            conclusion="DCF 需要收入增速、利润率、税率、折现率、长期增长率和 CAPEX 假设，目前仅能建立模型入口。",
            evidence_ids=evidence_ids,
            confidence=0.56,
        ),
    ]
