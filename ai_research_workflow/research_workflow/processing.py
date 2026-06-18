from __future__ import annotations

import json
import re
from html import unescape
from pathlib import Path

from .models import ProcessedDocument, RawSource
from .utils import ensure_dir, read_text, slug, stable_id


TAG_RE = re.compile(r"<[^>]+>")
SPACE_RE = re.compile(r"\s+")


def clean_document_text(path: Path) -> str:
    text = read_text(path)
    if path.suffix.lower() == ".json":
        try:
            data = json.loads(text)
            return json.dumps(data, ensure_ascii=False, indent=2)
        except json.JSONDecodeError:
            return text
    text = unescape(TAG_RE.sub(" ", text))
    return SPACE_RE.sub(" ", text).strip()


def process_sources(sources: list[RawSource], processed_root: Path) -> list[ProcessedDocument]:
    results: list[ProcessedDocument] = []
    for source in sources:
        source_path = Path(source.path)
        clean = clean_document_text(source_path)
        target_dir = ensure_dir(processed_root / slug(source.industry) / slug(source.company))
        clean_path = target_dir / f"{source.source_id}.txt"
        clean_path.write_text(clean, encoding="utf-8")
        words = len(clean.split())
        summary = clean[:600].replace("\n", " ")
        results.append(
            ProcessedDocument(
                document_id=stable_id("doc", source.source_id),
                source_id=source.source_id,
                clean_text_path=str(clean_path),
                word_count=words,
                summary=summary,
            )
        )
    return results
