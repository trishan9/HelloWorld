"""The sandbox must contain hostile code. These tests need Docker."""

import pytest

from helloworld import sandbox
from helloworld.cards import Library
from helloworld.checks import program_output, python_tests

pytestmark = [
    pytest.mark.docker,
    pytest.mark.skipif(not sandbox.available(), reason="Docker is not running"),
]
LIBRARY = Library()
PYTHON = LIBRARY.guide("python")


def run(code, timeout=10):
    return sandbox.run(PYTHON, {"main.py": code}, timeout=timeout)


def test_no_network():
    result = run("import socket; socket.create_connection(('1.1.1.1', 53), 3)")
    assert not result.success
    assert "Network is unreachable" in result.stderr


@pytest.mark.parametrize("path", ["/work/x", "/etc/x", "/usr/x"])
def test_read_only_filesystem(path):
    assert "Read-only file system" in run(f"open('{path}', 'w')").stderr


def test_not_root_and_no_capabilities():
    code = "import os; print(os.getuid(), [x for x in open('/proc/self/status') if 'CapEff' in x])"
    out = run(code).stdout
    assert out.startswith("65534")
    assert "0000000000000000" in out


def test_host_environment_is_hidden(monkeypatch):
    monkeypatch.setenv("SECRET_TOKEN", "hunter2")
    assert "hunter2" not in run("import os; print(dict(os.environ))").stdout


def test_timeout_removes_the_container(monkeypatch):
    monkeypatch.setattr(sandbox.uuid, "uuid4", lambda: type("U", (), {"hex": "timeouttest0"}))
    assert run("while True: pass", timeout=2).timed_out
    assert sandbox._docker("ps", "-q", "--filter", "name=timeouttest0").stdout == ""


def test_output_flood_is_cut_quickly(monkeypatch):
    monkeypatch.setattr(sandbox.uuid, "uuid4", lambda: type("U", (), {"hex": "floodtest000"}))
    result = run("while True: print('x' * 1000)", timeout=20)
    assert result.truncated
    assert not result.success
    assert len(result.stdout) <= sandbox.OUTPUT_LIMIT
    assert result.duration_ms < 15_000
    assert sandbox._docker("ps", "-q", "--filter", "name=floodtest000").stdout == ""


def test_memory_limit():
    assert run("x = bytearray(2 * 1024**3)").exit_code != 0


def test_process_limit():
    code = "import os, time\nfor _ in range(1000):\n    if os.fork() == 0: time.sleep(5)"
    assert "Resource temporarily unavailable" in run(code).stderr


@pytest.mark.parametrize("path", ["../x", "/etc/passwd", ""])
def test_unsafe_paths_are_refused(path):
    with pytest.raises(ValueError, match="unsafe"):
        sandbox.run(PYTHON, {path: "x"})


TESTS = "from solution import f\n\ndef test_f():\n    assert f(2) == 4\n"


def test_python_tests():
    check = python_tests(PYTHON, TESTS)
    assert check("def f(x): return x * 2").passed
    wrong = check("def f(x): return x + 3")
    assert "got: 5" in wrong.feedback
    assert "expected: 4" in wrong.feedback


@pytest.mark.parametrize("code", ["import sys; sys.exit(0)", "import os; os._exit(0)"])
def test_exiting_early_is_not_a_pass(code):
    assert not python_tests(PYTHON, TESTS)(code).passed


def test_share_counts_individual_tests():
    tests = TESTS + "\n\ndef test_g():\n    assert f(0) == 0\n"
    result = python_tests(PYTHON, tests)("def f(x): return x")
    assert (result.passed, result.share) == (False, 0.5)


def test_a_file_without_tests_is_not_a_pass():
    assert not python_tests(PYTHON, "x = 1")("").passed


def test_compiler_errors_get_a_hint():
    result = program_output(LIBRARY.guide("c"))("int main(void) { return count; }")
    assert "Hint: 'count' is unknown here" in result.feedback
