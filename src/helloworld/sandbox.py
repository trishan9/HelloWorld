"""Run untrusted code in a throwaway Docker container.

No network, read-only filesystem, no capabilities, unprivileged user, and limits
on memory, CPU, processes, time and output. There is deliberately no fallback
that runs code on the host.
"""

from __future__ import annotations

import hashlib
import subprocess
import tempfile
import threading
import time
import uuid
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

from .cards import Guide

OUTPUT_LIMIT = 64_000


class SandboxError(RuntimeError):
    """The sandbox itself could not run (as opposed to the code failing)."""


@dataclass(frozen=True)
class ExecutionResult:
    stdout: str
    stderr: str
    exit_code: int
    duration_ms: int
    timed_out: bool = False
    truncated: bool = False

    @property
    def success(self) -> bool:
        return self.exit_code == 0 and not self.timed_out and not self.truncated


def available() -> bool:
    try:
        return subprocess.run(["docker", "info"], capture_output=True, timeout=20).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


def _docker(*args: str, stdin: str | None = None) -> subprocess.CompletedProcess:
    try:
        return subprocess.run(["docker", *args], input=stdin, capture_output=True, text=True)
    except FileNotFoundError as exc:
        raise SandboxError("Docker is not installed; it is required to run code safely") from exc


def ensure_image(guide: Guide) -> str:
    """Return a local image for the guide, pulling or building it the first time."""
    tag = guide.image
    if guide.setup:
        recipe = f"FROM {guide.image}\nRUN {guide.setup}\n"
        tag = f"helloworld-{guide.id}:{hashlib.sha256(recipe.encode()).hexdigest()[:12]}"
    if _docker("image", "inspect", tag).returncode == 0:
        return tag
    done = _docker("build", "-t", tag, "-", stdin=recipe) if guide.setup else _docker("pull", tag)
    if done.returncode:
        raise SandboxError(f"Could not prepare {tag}: {done.stderr.strip()[-500:]}")
    return tag


def run(
    guide: Guide,
    files: dict[str, str],
    command: str | None = None,
    timeout: int | None = None,
) -> ExecutionResult:
    """Run `command` (default: the guide's own) with `files` mounted read-only at /work."""
    image = ensure_image(guide)
    limit = timeout or guide.timeout
    name = f"helloworld-{uuid.uuid4().hex[:12]}"
    with tempfile.TemporaryDirectory(prefix="helloworld-") as tmp:
        root = Path(tmp)
        root.chmod(0o755)
        for relative, content in files.items():
            pure = PurePosixPath(relative)
            if pure.is_absolute() or ".." in pure.parts or not pure.name:
                raise ValueError(f"unsafe file path: {relative!r}")
            target = root / pure
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content, encoding="utf-8")
        argv = [
            "docker", "run", "--rm", "--name", name, "--pull", "never",
            "--network", "none", "--read-only", "--cap-drop", "ALL",
            "--security-opt", "no-new-privileges", "--user", "65534:65534",
            "--memory", guide.memory, "--memory-swap", guide.memory,
            "--cpus", "2", "--pids-limit", "256", "--log-driver", "none",
            "--tmpfs", "/tmp:rw,exec,size=512m,mode=1777", "--env", "HOME=/tmp",
            "--volume", f"{root}:/work:ro", "--workdir", "/work",
            # Second time limit, inside the container, in case this process dies.
            "--entrypoint", "timeout", image, "-s", "KILL", str(limit + 5),
            "sh", "-c", command or guide.run,
        ]  # fmt: skip
        return _supervise(argv, name, limit)


def _supervise(argv: list[str], name: str, timeout: int) -> ExecutionResult:
    start = time.monotonic()
    proc = subprocess.Popen(argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    overflow = threading.Event()
    chunks: dict[str, bytearray] = {"out": bytearray(), "err": bytearray()}

    def kill() -> None:
        # Cut the output stream first: Docker cannot stop a container that is blocked on it.
        proc.kill()
        try:
            subprocess.run(["docker", "kill", name], capture_output=True, timeout=10)
        except subprocess.TimeoutExpired:
            pass  # the limit inside the container still applies

    def drain(stream, key: str) -> None:
        while block := stream.read1(8192):
            room = OUTPUT_LIMIT - len(chunks[key])
            chunks[key] += block[: max(room, 0)]
            if len(block) > room and not overflow.is_set():
                overflow.set()
                proc.kill()

    readers = [
        threading.Thread(target=drain, args=(proc.stdout, "out"), daemon=True),
        threading.Thread(target=drain, args=(proc.stderr, "err"), daemon=True),
    ]
    for reader in readers:
        reader.start()
    timed_out = False
    try:
        proc.wait(timeout)
        if overflow.is_set():
            kill()
    except subprocess.TimeoutExpired:
        timed_out = True
        kill()
        proc.wait()
    except BaseException:
        kill()
        raise
    for reader in readers:
        reader.join(5)
    stderr = chunks["err"].decode("utf-8", "replace")
    if proc.returncode == 125 and not (timed_out or overflow.is_set()):
        raise SandboxError(stderr.strip() or "docker run failed")
    return ExecutionResult(
        stdout=chunks["out"].decode("utf-8", "replace"),
        stderr=stderr,
        exit_code=proc.returncode,
        duration_ms=round((time.monotonic() - start) * 1000),
        timed_out=timed_out,
        truncated=overflow.is_set(),
    )
