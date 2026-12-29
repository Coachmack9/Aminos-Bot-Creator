import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import crawler
import prompts
import roi
import storage


def test_slugify():
    assert storage.slugify("Smith & Sons Plumbing, LLC") == "smith-sons-plumbing-llc"
    assert storage.slugify("../../etc") == "etc"


def test_client_dir_stays_inside_root(tmp_path):
    path = storage.client_dir("../escape", root=tmp_path)
    assert path.parent == tmp_path.resolve()
    with pytest.raises(ValueError):
        storage.client_dir("   ", root=tmp_path)


def test_save_package_keeps_clients_separate(tmp_path):
    a = storage.save_package("Acme HVAC", {"brief.md": "acme"}, root=tmp_path)
    b = storage.save_package("Bolt Electric", {"brief.md": "bolt"}, root=tmp_path)
    assert (a / "brief.md").read_text() == "acme"
    assert (b / "brief.md").read_text() == "bolt"
    assert a != b


def test_save_package_rejects_bad_filenames(tmp_path):
    with pytest.raises(ValueError):
        storage.save_package("Acme", {"../x.txt": "no"}, root=tmp_path)


def test_roi_math():
    result = roi.estimate_roi(10, 50, 400)
    assert result["missed_calls_per_month"] == 43
    assert result["revenue_at_risk_per_month"] == round(10 * 4.33 * 0.5 * 400)
    assert roi.estimate_roi(0, 50, 400) is None
    assert roi.estimate_roi(10, 0, 400) is None
    assert roi.format_roi(None) == ""


def test_normalize_url():
    assert crawler.normalize_url("smithplumbing.com") == "https://smithplumbing.com"
    assert crawler.normalize_url("ftp://x.com") is None
    assert crawler.normalize_url("") is None


def test_extract_text_drops_scripts():
    title, text = crawler.extract_text(
        b"<html><title>Hi</title><script>bad()</script><h1>Plumber</h1><p>We fix leaks.</p></html>"
    )
    assert title == "Hi"
    assert "bad()" not in text and "We fix leaks." in text


def test_brief_includes_trade_emergencies():
    brief = prompts.format_brief({"business_name": "Acme", "trade": "HVAC"})
    assert "carbon monoxide" in brief and "Acme" in brief


def test_site_content_is_capped():
    pages = {f"https://x.com/{i}": ("t", "word " * 2000) for i in range(20)}
    assert len(prompts.format_site_content(pages, max_total_chars=5000)) <= 5200
