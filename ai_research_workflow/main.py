from __future__ import annotations

import argparse
from pathlib import Path

from research_workflow.workflow import WorkflowOptions, run_workflow


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="AI investment research workflow")
    parser.add_argument("--company", default="NVIDIA", help="Company name")
    parser.add_argument("--ticker", default="NVDA", help="Ticker symbol")
    parser.add_argument("--industry", default="半导体", help="Industry name")
    parser.add_argument("--scope", choices=["company", "industry"], default="company")
    parser.add_argument("--auto-download", action="store_true", help="Download public filings and XBRL facts")
    parser.add_argument("--max-reports", type=int, default=1, help="Maximum filing documents to download")
    parser.add_argument("--output-dir", default="data/outputs", help="Output directory")
    parser.add_argument(
        "--user-agent",
        default="AIResearchWorkflow/0.1 contact@example.com",
        help="SEC requires a descriptive User-Agent with contact information",
    )
    return parser


def main() -> int:
    args = build_parser().parse_args()
    options = WorkflowOptions(
        company=args.company,
        ticker=args.ticker,
        industry=args.industry,
        scope=args.scope,
        auto_download=args.auto_download,
        max_reports=args.max_reports,
        output_dir=Path(args.output_dir),
        user_agent=args.user_agent,
    )
    result = run_workflow(options)
    print("项目工作流执行完成")
    print(f"Company: {result.company}")
    print(f"Ticker: {result.ticker}")
    print(f"Raw sources: {result.raw_source_count}")
    print(f"Evidence: {result.evidence_count}")
    print(f"Metrics: {result.metric_count}")
    print(f"Relationships: {result.relationship_count}")
    print(f"Opportunity score: {result.opportunity_score}")
    print(f"Report: {result.report_path}")
    print(f"Database: {result.database_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
