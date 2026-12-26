import runpy
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent
TREE = {"month": "2027-01", "login": "ada", "kind": "cherry", "planted": "2027-02-06"}
TREE |= {"place": "Godawari", "lat": 27.5, "lng": 85.3}


@pytest.fixture(scope="module")
def tool():
    path = ROOT / "community/send_card.py"
    if not path.exists():
        pytest.skip("only in the repository")
    return runpy.run_path(str(path))


def test_card_email_names_the_tree(tool):
    message = tool["compose"](TREE, b"\x89PNG...", "ada@example.com", "us@example.com")
    text = message.get_body(("plain",)).get_content()
    assert "January 2027" in text and "6 February 2027" in text and "Himalayan cherry" in text
    assert [p.get_filename() for p in message.iter_attachments()] == ["helloworld-tree-ada.png"]


def test_no_card_before_the_tree_is_planted(tool):
    with pytest.raises(SystemExit, match="no planting date"):
        tool["find_tree"]("Ada", {"trees": [{**TREE, "planted": None}]})
