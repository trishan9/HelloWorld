"""Refresh site/contributors.json: everyone on GitHub's contributor list, with one file they wrote.

Run from the repository root with full git history: python site/contributors.py
"""

import json
import os
import subprocess
import urllib.request
from pathlib import Path

REPO = os.environ.get("GITHUB_REPOSITORY", "trishan9/HelloWorld")
OUT = Path(__file__).with_name("contributors.json")
TEXT_LIMIT = 6000
DULL = (
    "readme",
    ".gitignore",
    ".metadata",
    ".fsproj",
    ".exe",
    ".css",
    "input.txt",
    "output",
    "eslint",
    "analysis_options",
)


def api(path: str) -> list[dict]:
    rows, page = [], 1
    while True:
        request = urllib.request.Request(
            f"https://api.github.com/repos/{REPO}/{path}?per_page=100&page={page}",
            headers={"User-Agent": "helloworld-site", "Accept": "application/vnd.github+json"},
        )
        if token := os.environ.get("GITHUB_TOKEN"):
            request.add_header("Authorization", f"Bearer {token}")
        with urllib.request.urlopen(request, timeout=30) as response:
            batch = json.load(response)
        rows += batch
        if len(batch) < 100:
            return rows
        page += 1


def git(*args: str) -> bytes:
    return subprocess.run(["git", *args], capture_output=True, check=True).stdout


def changes() -> dict[str, list[tuple[str, str]]]:
    """Commit id -> [(status, path)], newest commit first."""
    log = git("log", "--no-merges", "--no-renames", "-z", "--format=%x01%H", "--name-status")
    found = {}
    for part in log.decode("utf-8", "replace").split("\x01")[1:]:
        commit, _, rest = part.partition("\0")
        fields = [f.strip("\n") for f in rest.split("\0") if f.strip("\n")]
        found[commit] = list(zip(fields[::2], fields[1::2], strict=False))
    return found


def excerpt(commit: str, path: str) -> str | None:
    try:
        data = git("show", f"{commit}:{path}")
        text = data[:TEXT_LIMIT].decode("utf-8")
    except (subprocess.CalledProcessError, UnicodeDecodeError):
        return None
    lines = [line.expandtabs(4).rstrip() for line in text.splitlines()]
    while lines and not lines[0]:
        lines.pop(0)
    short = "\n".join(line[:64] for line in lines[:11]).rstrip()
    return short if len(short) > 10 and "\0" not in short else None


def main() -> None:
    authors = {c["sha"]: (c.get("author") or {}).get("login") for c in api("commits")}
    files: dict[str, list[tuple]] = {}
    for commit, touched in changes().items():
        for status, path in touched:
            if status in "AM" and authors.get(commit):
                dull = any(word in path.lower() for word in DULL)
                rank = (dull, status == "M", "hello" not in path.lower())
                files.setdefault(authors[commit], []).append((rank, commit, path, status))
    people = []
    for person in api("contributors"):
        if person["type"] != "User":
            continue
        entry = {"login": person["login"], "id": person["id"], "commits": person["contributions"]}
        for rank, commit, path, status in sorted(
            files.get(person["login"], []), key=lambda f: f[0]
        ):
            if rank[0]:
                break
            if code := excerpt(commit, path):
                entry |= {"file": path.rsplit("/", 1)[-1], "code": code, "added": status == "A"}
                break
        people.append(entry)
    if len(people) < 2:
        raise SystemExit("GitHub returned no contributors; keeping the old list")
    OUT.write_text(json.dumps(people, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{len(people)} contributors, {sum('code' in p for p in people)} with a program")


if __name__ == "__main__":
    main()
