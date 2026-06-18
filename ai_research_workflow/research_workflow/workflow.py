from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from .analysis import analyze_company
from .collector import collect_sources
from .evidence import extract_evidence_and_metrics
from .knowledge_graph import build_relationships
from .models import WorkflowResult
from .processing import process_sources
from .reporting import render_markdown_report, write_report
from .scoring import score_opportunity
from .storage import ResearchDatabase
from .utils import ensure_dir, stable_id, write_json
from .valuation import valuation_summary


@dataclass
class WorkflowOptions:
    company: str
    ticker: str
    industry: str
    scope: str = "company"
    auto_download: bool = False
    max_reports: int = 1
    output_dir: Path = Path("data/outputs")
    user_agent: str = "AIResearchWorkflow/0.1 contact@example.com"


def run_workflow(options: WorkflowOptions) -> WorkflowResult:
    project_root = Path.cwd()
    data_root = project_root / "data"
    raw_root = ensure_dir(data_root / "raw")
    processed_root = ensure_dir(data_root / "processed")
    db_path = data_root / "research_db" / "research.db"

    db = ResearchDatabase(db_path)
    sources = collect_sources(
        company=options.company,
        ticker=options.ticker,
        industry=options.industry,
        raw_root=raw_root,
        auto_download=options.auto_download,
        max_reports=options.max_reports,
        user_agent=options.user_agent,
    )
    documents = process_sources(sources, processed_root)
    evidence, metrics, entities = extract_evidence_and_metrics(
        sources,
        documents,
        options.company,
        options.ticker,
        options.industry,
    )
    extra_entities, relationships = build_relationships(options.company, options.industry, evidence)
    entities.extend(extra_entities)
    analysis = analyze_company(options.company, options.industry, metrics)
    valuations = valuation_summary(options.company, metrics)
    opportunity = score_opportunity(options.company, metrics)

    db.upsert_raw_sources(sources)
    db.upsert_processed_documents(documents)
    db.upsert_entities(entities)
    db.upsert_relationships(relationships)
    db.upsert_evidence(evidence)
    db.upsert_metrics(metrics)

    output_dir = ensure_dir(options.output_dir)
    write_json(output_dir / "evidence.json", [row.__dict__ for row in evidence])
    write_json(output_dir / "metrics.json", [row.__dict__ for row in metrics])
    write_json(
        output_dir / "knowledge_graph.json",
        {
            "entities": [row.__dict__ for row in entities],
            "relationships": [row.__dict__ for row in relationships],
        },
    )
    markdown = render_markdown_report(
        options.company,
        options.ticker,
        options.industry,
        evidence,
        metrics,
        relationships,
        analysis,
        valuations,
        opportunity,
    )
    report_path, html_path = write_report(output_dir, markdown)
    db.save_output(stable_id("output", options.company, options.ticker), "markdown_report", report_path, {"html": str(html_path)})
    db.close()

    return WorkflowResult(
        company=options.company,
        ticker=options.ticker.upper(),
        raw_source_count=len(sources),
        evidence_count=len(evidence),
        metric_count=len(metrics),
        relationship_count=len(relationships),
        opportunity_score=opportunity.opportunity_score,
        report_path=report_path,
        database_path=db_path,
    )
