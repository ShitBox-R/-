from __future__ import annotations

import json
import urllib.request
from pathlib import Path
from typing import Any

from .models import RawSource
from .utils import ensure_dir, slug, stable_id, utc_now


class SecClient:
    base_headers: dict[str, str]

    def __init__(self, user_agent: str) -> None:
        self.base_headers = {
            "User-Agent": user_agent,
            "Accept-Encoding": "identity",
            "Host": "www.sec.gov",
        }

    def _get_bytes(self, url: str, host: str | None = None) -> bytes:
        headers = dict(self.base_headers)
        if host:
            headers["Host"] = host
        request = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(request, timeout=30) as response:
            return response.read()

    def _get_json(self, url: str, host: str | None = None) -> dict[str, Any]:
        return json.loads(self._get_bytes(url, host=host).decode("utf-8"))

    def ticker_to_cik(self, ticker: str) -> tuple[str, str]:
        data = self._get_json("https://www.sec.gov/files/company_tickers.json")
        ticker_upper = ticker.upper()
        for row in data.values():
            if row.get("ticker", "").upper() == ticker_upper:
                return str(row["cik_str"]).zfill(10), row.get("title", ticker_upper)
        raise ValueError(f"SEC ticker mapping not found for {ticker}")

    def download_company_sources(
        self,
        company: str,
        ticker: str,
        industry: str,
        raw_root: Path,
        max_reports: int = 1,
    ) -> list[RawSource]:
        cik, sec_title = self.ticker_to_cik(ticker)
        company_dir = ensure_dir(raw_root / slug(industry) / slug(company or sec_title) / "sec")
        sources: list[RawSource] = []

        facts_url = f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json"
        facts_path = company_dir / f"CIK{cik}_companyfacts.json"
        facts_bytes = self._get_bytes(facts_url, host="data.sec.gov")
        facts_path.write_bytes(facts_bytes)
        sources.append(
            RawSource(
                source_id=stable_id("source", ticker, "companyfacts", cik),
                source_type="sec_companyfacts",
                company=company or sec_title,
                ticker=ticker.upper(),
                industry=industry,
                path=str(facts_path),
                url=facts_url,
                collected_at=utc_now(),
                metadata={"cik": cik, "sec_title": sec_title},
            )
        )

        submissions_url = f"https://data.sec.gov/submissions/CIK{cik}.json"
        submissions_path = company_dir / f"CIK{cik}_submissions.json"
        submissions = self._get_json(submissions_url, host="data.sec.gov")
        submissions_path.write_text(json.dumps(submissions, ensure_ascii=False, indent=2), encoding="utf-8")
        sources.append(
            RawSource(
                source_id=stable_id("source", ticker, "submissions", cik),
                source_type="sec_submissions",
                company=company or sec_title,
                ticker=ticker.upper(),
                industry=industry,
                path=str(submissions_path),
                url=submissions_url,
                collected_at=utc_now(),
                metadata={"cik": cik, "sec_title": sec_title},
            )
        )

        recent = submissions.get("filings", {}).get("recent", {})
        forms = recent.get("form", [])
        accessions = recent.get("accessionNumber", [])
        primary_docs = recent.get("primaryDocument", [])
        dates = recent.get("filingDate", [])
        downloaded = 0
        for idx, form in enumerate(forms):
            if form != "10-K":
                continue
            accession = accessions[idx]
            primary_doc = primary_docs[idx]
            accession_dir = accession.replace("-", "")
            cik_no_zero = str(int(cik))
            filing_url = f"https://www.sec.gov/Archives/edgar/data/{cik_no_zero}/{accession_dir}/{primary_doc}"
            filing_path = company_dir / f"{dates[idx]}_{accession}_{primary_doc}"
            filing_path.write_bytes(self._get_bytes(filing_url))
            sources.append(
                RawSource(
                    source_id=stable_id("source", ticker, "10k", accession),
                    source_type="sec_10k",
                    company=company or sec_title,
                    ticker=ticker.upper(),
                    industry=industry,
                    path=str(filing_path),
                    url=filing_url,
                    collected_at=utc_now(),
                    metadata={"cik": cik, "accession": accession, "filing_date": dates[idx], "form": form},
                )
            )
            downloaded += 1
            if downloaded >= max_reports:
                break
        return sources
