from __future__ import annotations

from pathlib import Path

from .models import RawSource
from .sec_client import SecClient
from .utils import ensure_dir, slug, stable_id, utc_now


def sample_source(company: str, ticker: str, industry: str, raw_root: Path) -> list[RawSource]:
    target_dir = ensure_dir(raw_root / slug(industry) / slug(company) / "sample")
    path = target_dir / "sample_research_input.txt"
    text = f"""
{company} ({ticker}) is analyzed as a sample company in the {industry} industry.
The platform should replace this sample with annual reports, SEC filings, earnings calls,
industry reports, government data, patent data, and competitor data.
Sample evidence: revenue scale, R&D intensity, supply chain dependency, customer concentration,
gross margin trend, operating cash flow, capital expenditure, and industry growth are core factors.
"""
    path.write_text(text.strip(), encoding="utf-8")
    return [
        RawSource(
            source_id=stable_id("source", company, ticker, "sample"),
            source_type="sample_text",
            company=company,
            ticker=ticker.upper(),
            industry=industry,
            path=str(path),
            url="local://sample_research_input.txt",
            collected_at=utc_now(),
            metadata={"mode": "offline_sample"},
        )
    ]


def collect_sources(
    company: str,
    ticker: str,
    industry: str,
    raw_root: Path,
    auto_download: bool,
    max_reports: int,
    user_agent: str,
) -> list[RawSource]:
    if not auto_download:
        return sample_source(company, ticker, industry, raw_root)
    try:
        return SecClient(user_agent).download_company_sources(company, ticker, industry, raw_root, max_reports)
    except Exception as exc:
        fallback = sample_source(company, ticker, industry, raw_root)
        fallback[0].metadata["download_error"] = str(exc)
        return fallback
