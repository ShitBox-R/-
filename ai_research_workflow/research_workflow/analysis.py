from __future__ import annotations

from .models import AnalysisResult, Metric


def _metric(metrics: list[Metric], name: str) -> Metric | None:
    matches = [row for row in metrics if row.metric_name == name and row.value is not None]
    return matches[0] if matches else None


def analyze_company(company: str, industry: str, metrics: list[Metric]) -> list[AnalysisResult]:
    revenue = _metric(metrics, "Revenue")
    gross = _metric(metrics, "GrossProfit")
    operating_cash_flow = _metric(metrics, "OperatingCashFlow")
    capex = _metric(metrics, "CAPEX")
    rd = _metric(metrics, "R&D")
    net_income = _metric(metrics, "NetIncome")

    results: list[AnalysisResult] = []
    if revenue and gross and revenue.value:
        margin = gross.value / revenue.value
        results.append(
            AnalysisResult(
                topic="盈利能力",
                conclusion=f"{company} 最近可得年度毛利率约为 {margin:.1%}，显示其产品/服务具备一定定价能力。",
                basis=[f"Revenue={revenue.value}", f"GrossProfit={gross.value}"],
                evidence_ids=[revenue.evidence_id, gross.evidence_id],
                confidence=0.82,
                inference=True,
            )
        )
    if operating_cash_flow and capex and revenue and revenue.value:
        fcf = operating_cash_flow.value - abs(capex.value)
        fcf_margin = fcf / revenue.value
        results.append(
            AnalysisResult(
                topic="现金流与资本开支",
                conclusion=f"{company} 最近可得年度估算 FCF margin 约为 {fcf_margin:.1%}，CAPEX 对现金流质量影响需要持续跟踪。",
                basis=[f"OperatingCashFlow={operating_cash_flow.value}", f"CAPEX={capex.value}", f"Revenue={revenue.value}"],
                evidence_ids=[operating_cash_flow.evidence_id, capex.evidence_id, revenue.evidence_id],
                confidence=0.78,
                inference=True,
            )
        )
    if rd and revenue and revenue.value:
        rd_ratio = rd.value / revenue.value
        results.append(
            AnalysisResult(
                topic="研发强度",
                conclusion=f"{company} R&D / Revenue 约为 {rd_ratio:.1%}，该指标可作为技术壁垒和未来产品周期的观察入口。",
                basis=[f"R&D={rd.value}", f"Revenue={revenue.value}"],
                evidence_ids=[rd.evidence_id, revenue.evidence_id],
                confidence=0.76,
                inference=True,
            )
        )
    if net_income and revenue and revenue.value:
        net_margin = net_income.value / revenue.value
        results.append(
            AnalysisResult(
                topic="净利率",
                conclusion=f"{company} 最近可得年度净利率约为 {net_margin:.1%}，需结合行业周期、竞争格局和费用投放判断可持续性。",
                basis=[f"NetIncome={net_income.value}", f"Revenue={revenue.value}"],
                evidence_ids=[net_income.evidence_id, revenue.evidence_id],
                confidence=0.78,
                inference=True,
            )
        )

    if not results:
        results.append(
            AnalysisResult(
                topic="数据缺口",
                conclusion=f"当前 {company} 的结构化财务数据不足，报告只能形成研究框架，不能形成高置信度投资结论。",
                basis=["No structured financial metrics extracted"],
                evidence_ids=[],
                confidence=0.45,
                inference=True,
            )
        )
    results.append(
        AnalysisResult(
            topic="行业位置",
            conclusion=f"{company} 被归入 {industry} 研究框架；后续应补充同行公司、上下游、政策、市场份额和周期位置数据。",
            basis=["Research scope classification"],
            evidence_ids=[],
            confidence=0.55,
            inference=True,
        )
    )
    return results
