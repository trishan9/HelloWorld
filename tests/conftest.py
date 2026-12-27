import pytest

from helloworld import sandbox


def pytest_collection_modifyitems(items):
    """Without Docker, skip the tests that need it instead of failing them."""
    needs = [item for item in items if item.get_closest_marker("docker")]
    if needs and not sandbox.available():
        for item in needs:
            item.add_marker(pytest.mark.skip(reason="Docker is not running"))
