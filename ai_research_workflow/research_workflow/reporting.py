from __future__ import annotations

import html
from pathlib import Path

from .models import AnalysisResult, Evidence, Metric, OpportunityResult, Relationship, ValuationResult
from .utils import ensure_dir


def _fmt_value(metric: Metric) -> str:
    if metric.value is None:
        return "N/A"
    if abs(metric.value) >= 1_000_000_000:
        return f"{metric.value / 1_000_000_000:.2f}bn {metric.unit}"
    if abs(metric.value) >= 1_000_000:
        return f"{metric.value / 1_000_000:.2f}mn {metric.unit}"
    return f"{metric.value:.2f} {metric.unit}"


def render_markdown_report(
    company: str,
    ticker: str,
    industry: str,
    evidence: list[Evidence],
    metrics: list[Metric],
    relationships: list[Relationship],
    analysis: list[AnalysisResult],
    valuations: list[ValuationResult],
    opportunity: OpportunityResult,
) -> str:
    lines: list[str] = []
    lines.append(f"# {company}（{ticker}）投资研究报告")
    lines.append("")
    lines.append(f"行业：{industry}")
    lines.append("评级：研究优先级，不构成投资建议")
    lines.append(f"机会评分：{opportunity.opportunity_score} / 100（{opportunity.priority}）")
    lines.append("")
    lines.append("## 投资要点")
    lines.append("")
    lines.append(f"- {opportunity.thesis}")
    for item in analysis[:4]:
        tag = "系统推断" if item.inference else "原始证据"
        lines.append(f"- [{tag}] {item.conclusion}")
    lines.append("")
    lines.append("## 核心财务指标")
    lines.append("")
    lines.append("| 指标 | 数值 | 财年 | 证据 |")
    lines.append("| --- | ---: | ---: | --- |")
    for metric in metrics:
        lines.append(f"| {metric.metric_name} | {_fmt_value(metric)} | {metric.fiscal_year or ''} | {metric.evidence_id} |")
    if not metrics:
        lines.append("| 数据缺口 | N/A |  | 未抽取到结构化指标 |")
    lines.append("")
    lines.append("## 行业与公司位置")
    lines.append("")
    lines.append(f"- 公司被纳入 `{industry}` 框架，后续应按行业分类维护同业公司、上下游公司和政策数据。")
    lines.append(f"- 当前知识图谱关系数：{len(relationships)}。所有关系均带 evidence id 或标记为低置信度推断。")
    lines.append("")
    lines.append("## 分析结论")
    lines.append("")
    for item in analysis:
        lines.append(f"### {item.topic}")
        lines.append("")
        lines.append(item.conclusion)
        lines.append("")
        if item.basis:
            lines.append("依据：")
            for basis in item.basis:
                lines.append(f"- {basis}")
        if item.evidence_ids:
            lines.append(f"证据链：{', '.join(item.evidence_ids)}")
        lines.append("")
    lines.append("## 估值分析")
    lines.append("")
    for val in valuations:
        lines.append(f"- {val.method}: {val.conclusion} 证据链：{', '.join(val.evidence_ids) or '数据缺口'}")
    lines.append("")
    lines.append("## 风险提示")
    lines.append("")
    lines.append("- 原始数据覆盖不足可能导致行业和公司判断偏差。")
    lines.append("- SEC/XBRL 数据与公司口径、非 GAAP 调整口径可能存在差异。")
    lines.append("- 尚未接入实时价格、市场份额、政策、专利、新闻和卖方报告数据库。")
    lines.append("- 本报告包含系统推断，推断均需由后续证据验证。")
    lines.append("")
    lines.append("## 证据链索引")
    lines.append("")
    for ev in evidence[:30]:
        quote = ev.quote.replace("\n", " ")[:280]
        lines.append(f"- `{ev.evidence_id}` 来源 `{ev.source_type}` 置信度 {ev.confidence:.2f}: {ev.claim} | 原文/数据：{quote}")
    return "\n".join(lines).strip() + "\n"


def markdown_to_html(markdown: str) -> str:
    escaped = html.escape(markdown)
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Research Report</title>
  <style>
    body {{ max-width: 960px; margin: 0 auto; padding: 32px; font-family: Arial, "Microsoft YaHei", sans-serif; line-height: 1.65; color: #172033; }}
    pre {{ white-space: pre-wrap; font-family: inherit; }}
  </style>
</head>
<body><pre>{escaped}</pre></body></html>"""


def write_report(output_dir: Path, markdown: str) -> tuple[Path, Path]:
    ensure_dir(output_dir)
    md_path = output_dir / "research_report.md"
    html_path = output_dir / "research_report.html"
    md_path.write_text(markdown, encoding="utf-8")
    html_path.write_text(markdown_to_html(markdown), encoding="utf-8")
    return md_path, html_path
