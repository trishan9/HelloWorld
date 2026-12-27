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


def test_shared_links_show_a_title_and_a_picture(pages):
    for page in pages.values():
        assert "$share" not in page
        assert page.count('property="og:title"') == 1
        picture = re.search(r'og:image" content="https://[^/]+/([^"]+)"', page)[1]
        assert (ROOT / "_site" / picture).is_file()


def test_the_demo_video_is_there_with_captions(pages):
    files = re.findall(r'"(media/[^"]+)"', pages["index.html"])
    assert {Path(f).suffix for f in files} == {".mp4", ".vtt", ".webp"}
    assert all((ROOT / "_site" / f).is_file() for f in files)
