import sys
import threading
from functools import partial
from http.server import HTTPServer, SimpleHTTPRequestHandler
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import llm
import onboarding
import storage


def _serve(directory):
    handler = partial(SimpleHTTPRequestHandler, directory=str(directory))
    handler.log_message = lambda *a, **k: None
    server = HTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def test_full_pipeline_with_mocked_claude(tmp_path, monkeypatch):
    site = tmp_path / "site"
    site.mkdir()
    (site / "index.html").write_text(
        "<html><title>Acme Plumbing</title><h1>Acme Plumbing</h1>"
        "<p>24/7 drain cleaning in Worcester.</p><a href='about.html'>About</a></html>"
    )
    (site / "about.html").write_text("<html><p>Family owned since 1999.</p></html>")
    server = _serve(site)
    calls = []

    def fake_ask(system, user, max_tokens=8000):
        calls.append((system[:40], user))
        return "FAKE OUTPUT"

    monkeypatch.setattr(llm, "ask", fake_ask)
    intake = {
        "business_name": "Acme Plumbing", "trade": "Plumbing",
        "website": f"http://127.0.0.1:{server.server_port}",
        "missed_calls_per_week": 10, "close_rate_pct": 50, "avg_job_value": 400,
    }
    pages, links = onboarding.collect_site(intake)
    server.shutdown()
    assert any("drain cleaning" in text for _, text in pages.values())
    assert len(links) >= 1

    files = onboarding.build_package(intake, pages, links)
    assert set(files) == {"agent_prompt.txt", "faqs.txt", "owner_summary.md", "brief.md", "site_pages.txt"}
    assert len(calls) == 3
    assert "drain cleaning" in calls[0][1]
    assert "$" in calls[2][1] and "estimate" in calls[2][1]  # ROI text reached the summary call

    folder = storage.save_package("Acme Plumbing", files, root=tmp_path / "clients")
    assert (folder / "agent_prompt.txt").exists()
