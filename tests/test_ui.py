import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from streamlit.testing.v1 import AppTest


def test_ui_requires_name_and_website():
    at = AppTest.from_file(str(Path(__file__).resolve().parent.parent / "main.py")).run(timeout=30)
    assert not at.exception
    at.button[0].click().run(timeout=30)
    assert any("required" in e.value for e in at.error)
