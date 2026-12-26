"""The website is built from the same files as everything else; check what visitors click."""

import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent


@pytest.fixture(scope="module")
def pages():
    if not (ROOT / "site/build.py").exists():
        pytest.skip("only in the repository")
    subprocess.run([sys.executable, "site/build.py"], cwd=ROOT, check=True, capture_output=True)
    return {p.name: p.read_text(encoding="utf-8") for p in (ROOT / "_site").glob("*.html")}


def test_every_link_to_a_file_in_the_repository_exists(pages):
    found = {p for page in pages.values() for p in re.findall(r"/blob/main/([^\"#\s<]+)", page)}
    assert len(found) > 100
    assert [p for p in sorted(found) if not (ROOT / p).exists()] == []


def test_leaderboard_never_shows_a_tree_that_is_not_planted(pages):
    assert "Preview" in (ROOT / "site/leaderboard.js").read_text(encoding="utf-8")
    trees = re.search(r'"trees": (\[.*?\]), "plots"', pages["leaderboard.html"])[1]
    assert '"planted": null' not in trees
