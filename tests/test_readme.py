"""Links in the documents lead somewhere, and the README also works on PyPI."""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).parents[1]
REPO = "https://github.com/trishan9/HelloWorld/"
RAW = "https://raw.githubusercontent.com/trishan9/HelloWorld/main/"
sys.path.insert(0, str(ROOT / "site"))


def test_readme_links_work_away_from_github():
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    links = re.findall(r'\]\(([^)]+)\)|(?:src|href)="([^"]+)"', text)
    links = [a or b for a, b in links]
    assert links
    assert [link for link in links if not link.startswith("https://")] == []
    for link in links:
        if link.startswith(RAW):
            assert (ROOT / link.removeprefix(RAW)).is_file(), link
        kind, _, path = link.removeprefix(REPO).partition("/main/")
        if link.startswith(REPO) and path:
            target = ROOT / path.split("#")[0]
            assert target.exists(), link
            assert kind == ("tree" if target.is_dir() else "blob"), link


def anchors(path: Path) -> set[str]:
    """The names GitHub gives to a document's headings."""
    text = re.sub(r"^ *(`{3,}).*?^ *\1`*$", "", path.read_text(encoding="utf-8"), flags=re.M | re.S)
    titles = re.findall(r"^#+ (.+)$", text, flags=re.M)
    return {re.sub(r"[^\w\- ]", "", t.strip().lower()).replace(" ", "-") for t in titles}


def test_links_between_documents_work():
    pages = [ROOT / "README.md", ROOT / "CONTRIBUTING.md", *(ROOT / "docs").rglob("*.md")]
    pages += [ROOT / "model/README.md", ROOT / "community/README.md", ROOT / "site/template.html"]
    for page in pages:
        text = page.read_text(encoding="utf-8")
        for a, b in re.findall(r'\]\(([^)\s]+)\)|(?:src|href)="([^"]+)"', text):
            link = (a or b).replace("$repo/", REPO)
            if link.startswith(REPO + "blob/main/"):
                path, _, name = link.removeprefix(REPO + "blob/main/").partition("#")
                target = ROOT / path
            elif page.suffix == ".html" or re.match(r"[a-z]+:", link):
                continue
            else:
                path, _, name = link.partition("#")
                target = page.parent / path if path else page
            assert target.exists(), f"{page.name}: {link}"
            if name and target.suffix == ".md":
                assert name in anchors(target), f"{page.name}: {link}"


def test_pictures_match_the_results():
    import images

    for draw in (images.banner, images.vote, images.results):
        saved = (images.OUT / f"{draw.__name__}.svg").read_text(encoding="utf-8")
        assert saved == draw(), "Run: uv run python site/images.py"
