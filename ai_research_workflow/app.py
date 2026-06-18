from __future__ import annotations

import html
import socketserver
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from research_workflow.workflow import WorkflowOptions, run_workflow


PORT = 8502


def page(body: str) -> bytes:
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>AI Investment Research Workflow</title>
  <style>
    body {{ margin: 0; font-family: Arial, "Microsoft YaHei", sans-serif; color: #172033; background: #f6f7f9; }}
    header {{ background: #111827; color: white; padding: 20px 28px; }}
    main {{ max-width: 1040px; margin: 0 auto; padding: 28px; }}
    form {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 12px; align-items: end; background: white; padding: 18px; border: 1px solid #d9dee7; border-radius: 8px; }}
    label {{ display: grid; gap: 6px; font-size: 13px; color: #3d4658; }}
    input, select {{ height: 38px; padding: 0 10px; border: 1px solid #c9d0dc; border-radius: 6px; font-size: 14px; }}
    button {{ height: 38px; border: 0; border-radius: 6px; background: #0f766e; color: white; font-weight: 700; cursor: pointer; }}
    section {{ margin-top: 18px; background: white; border: 1px solid #d9dee7; border-radius: 8px; padding: 18px; }}
    pre {{ white-space: pre-wrap; line-height: 1.5; overflow-x: auto; }}
    a {{ color: #0f766e; }}
  </style>
</head>
<body>
  <header><h1>AI Investment Research Workflow</h1></header>
  <main>
    <form method="post" action="/run">
      <label>公司<input name="company" value="NVIDIA"></label>
      <label>股票代码<input name="ticker" value="NVDA"></label>
      <label>行业<input name="industry" value="半导体"></label>
      <label>数据模式
        <select name="auto_download">
          <option value="yes">自动下载公开数据</option>
          <option value="no">离线样例</option>
        </select>
      </label>
      <button type="submit">生成研究报告</button>
    </form>
    {body}
  </main>
</body>
</html>""".encode("utf-8")


class Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        if self.path.startswith("/report"):
            path = Path("data/outputs/research_report.html")
            if path.exists():
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.end_headers()
                self.wfile.write(path.read_bytes())
                return
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(page("<section><p>输入公司、股票代码和行业后生成可追溯研究报告。</p></section>"))

    def do_POST(self) -> None:
        if self.path != "/run":
            self.send_error(404)
            return
        length = int(self.headers.get("Content-Length", "0"))
        payload = self.rfile.read(length).decode("utf-8")
        data = urllib.parse.parse_qs(payload)
        options = WorkflowOptions(
            company=data.get("company", ["NVIDIA"])[0],
            ticker=data.get("ticker", ["NVDA"])[0],
            industry=data.get("industry", ["半导体"])[0],
            scope="company",
            auto_download=data.get("auto_download", ["yes"])[0] == "yes",
            max_reports=1,
            output_dir=Path("data/outputs"),
        )
        result = run_workflow(options)
        body = f"""<section>
<h2>报告已生成</h2>
<p><a href="/report" target="_blank">打开研究报告 HTML</a></p>
<pre>{html.escape(str(result))}</pre>
</section>"""
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(page(body))


class ReusableServer(ThreadingHTTPServer):
    allow_reuse_address = True


def main() -> int:
    socketserver.ThreadingTCPServer.allow_reuse_address = True
    server = ReusableServer(("127.0.0.1", PORT), Handler)
    print(f"App running at http://127.0.0.1:{PORT}")
    server.serve_forever()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
