from __future__ import annotations

import json
import sqlite3
from dataclasses import asdict
from pathlib import Path
from typing import Iterable

from .models import (
    Entity,
    Evidence,
    Metric,
    ProcessedDocument,
    RawSource,
    Relationship,
)
from .utils import ensure_dir


class ResearchDatabase:
    def __init__(self, path: Path) -> None:
        ensure_dir(path.parent)
        self.path = path
        self.conn = sqlite3.connect(path)
        self.conn.execute("PRAGMA foreign_keys = ON")
        self.init_schema()

    def init_schema(self) -> None:
        self.conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS raw_sources (
                source_id TEXT PRIMARY KEY,
                source_type TEXT,
                company TEXT,
                ticker TEXT,
                industry TEXT,
                path TEXT,
                url TEXT,
                collected_at TEXT,
                metadata_json TEXT
            );

            CREATE TABLE IF NOT EXISTS processed_documents (
                document_id TEXT PRIMARY KEY,
                source_id TEXT,
                clean_text_path TEXT,
                word_count INTEGER,
                summary TEXT
            );

            CREATE TABLE IF NOT EXISTS entities (
                entity_id TEXT PRIMARY KEY,
                entity_type TEXT,
                name TEXT,
                metadata_json TEXT
            );

            CREATE TABLE IF NOT EXISTS relationships (
                relationship_id TEXT PRIMARY KEY,
                source_entity TEXT,
                relation_type TEXT,
                target_entity TEXT,
                evidence_ids_json TEXT,
                confidence REAL
            );

            CREATE TABLE IF NOT EXISTS evidence (
                evidence_id TEXT PRIMARY KEY,
                source_id TEXT,
                claim TEXT,
                quote TEXT,
                source_type TEXT,
                confidence REAL,
                metadata_json TEXT
            );

            CREATE TABLE IF NOT EXISTS metrics (
                metric_id TEXT PRIMARY KEY,
                company TEXT,
                ticker TEXT,
                metric_name TEXT,
                value REAL,
                unit TEXT,
                fiscal_year INTEGER,
                source_id TEXT,
                evidence_id TEXT
            );

            CREATE TABLE IF NOT EXISTS research_outputs (
                output_id TEXT PRIMARY KEY,
                output_type TEXT,
                path TEXT,
                metadata_json TEXT
            );
            """
        )
        self.conn.commit()

    def upsert_raw_sources(self, rows: Iterable[RawSource]) -> None:
        self.conn.executemany(
            """
            INSERT OR REPLACE INTO raw_sources VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            [
                (
                    row.source_id,
                    row.source_type,
                    row.company,
                    row.ticker,
                    row.industry,
                    row.path,
                    row.url,
                    row.collected_at,
                    json.dumps(row.metadata, ensure_ascii=False),
                )
                for row in rows
            ],
        )
        self.conn.commit()

    def upsert_processed_documents(self, rows: Iterable[ProcessedDocument]) -> None:
        self.conn.executemany(
            "INSERT OR REPLACE INTO processed_documents VALUES (?, ?, ?, ?, ?)",
            [(row.document_id, row.source_id, row.clean_text_path, row.word_count, row.summary) for row in rows],
        )
        self.conn.commit()

    def upsert_entities(self, rows: Iterable[Entity]) -> None:
        self.conn.executemany(
            "INSERT OR REPLACE INTO entities VALUES (?, ?, ?, ?)",
            [(row.entity_id, row.entity_type, row.name, json.dumps(row.metadata, ensure_ascii=False)) for row in rows],
        )
        self.conn.commit()

    def upsert_relationships(self, rows: Iterable[Relationship]) -> None:
        self.conn.executemany(
            "INSERT OR REPLACE INTO relationships VALUES (?, ?, ?, ?, ?, ?)",
            [
                (
                    row.relationship_id,
                    row.source_entity,
                    row.relation_type,
                    row.target_entity,
                    json.dumps(row.evidence_ids, ensure_ascii=False),
                    row.confidence,
                )
                for row in rows
            ],
        )
        self.conn.commit()

    def upsert_evidence(self, rows: Iterable[Evidence]) -> None:
        self.conn.executemany(
            "INSERT OR REPLACE INTO evidence VALUES (?, ?, ?, ?, ?, ?, ?)",
            [
                (
                    row.evidence_id,
                    row.source_id,
                    row.claim,
                    row.quote,
                    row.source_type,
                    row.confidence,
                    json.dumps(row.metadata, ensure_ascii=False),
                )
                for row in rows
            ],
        )
        self.conn.commit()

    def upsert_metrics(self, rows: Iterable[Metric]) -> None:
        self.conn.executemany(
            "INSERT OR REPLACE INTO metrics VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            [
                (
                    row.metric_id,
                    row.company,
                    row.ticker,
                    row.metric_name,
                    row.value,
                    row.unit,
                    row.fiscal_year,
                    row.source_id,
                    row.evidence_id,
                )
                for row in rows
            ],
        )
        self.conn.commit()

    def save_output(self, output_id: str, output_type: str, path: Path, metadata: dict) -> None:
        self.conn.execute(
            "INSERT OR REPLACE INTO research_outputs VALUES (?, ?, ?, ?)",
            (output_id, output_type, str(path), json.dumps(metadata, ensure_ascii=False)),
        )
        self.conn.commit()

    def close(self) -> None:
        self.conn.close()
