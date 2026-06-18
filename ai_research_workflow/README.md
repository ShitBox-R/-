# AI Investment Research Workflow

This is a local-first AI investment research workflow scaffold.

It is designed around evidence traceability:

```text
Conclusion -> Analysis -> Metrics -> Evidence -> Raw Source
```

## Quick Start

Run an offline sample report:

```powershell
python main.py --company NVIDIA --ticker NVDA --industry 半导体
```

Run with SEC data download:

```powershell
python main.py --company NVIDIA --ticker NVDA --industry 半导体 --auto-download
```

Start the local app entrance:

```powershell
python app.py
```

Then open:

```text
http://localhost:8502
```

## Output

Generated artifacts are written under `data/outputs/`:

- `research_report.md`
- `research_report.html`
- `evidence.json`
- `metrics.json`
- `knowledge_graph.json`

The SQLite research database is written to:

```text
data/research_db/research.db
```
