"""Runs inside the sandbox: call several versions of solution.py and print what each returns.

usage: python _probe.py TOKEN probes.json   (each version is in c0/, c1/, ...)
"""

import concurrent.futures
import contextlib
import hashlib
import io
import json
import os
import re
import subprocess
import sys

LIMIT = 6  # seconds for one version


def plain(value, depth=0):
    """A text form that is equal for equal results: no addresses, no float noise."""
    if isinstance(value, float):
        return f"{value:.6g}"
    if depth < 6 and type(value) in (list, tuple):
        inner = ", ".join(plain(v, depth + 1) for v in value)
        return f"[{inner}]" if type(value) is list else f"({inner})"
    if depth < 6 and type(value) is dict:
        pairs = (f"{plain(k, depth + 1)}: {plain(v, depth + 1)}" for k, v in value.items())
        return "{" + ", ".join(pairs) + "}"
    if type(value) in (set, frozenset):
        return "set(" + ", ".join(sorted(plain(v, depth + 1) for v in value)) + ")"
    return re.sub(r" at 0x[0-9a-f]+", "", repr(value))


def short(text):
    """Long results by their start and a fingerprint, so the reply stays small."""
    if len(text) <= 48:
        return text
    return f"{text[:32]}...{hashlib.sha256(text.encode('utf-8', 'replace')).hexdigest()[:12]}"


def one(probes):
    """Child process: run every probe against the solution.py in this folder."""
    scope, out = {}, []
    with contextlib.redirect_stdout(io.StringIO()):
        try:
            exec("from solution import *", scope)
            import solution

            scope.update({k: v for k, v in vars(solution).items() if not k.startswith("__")})
        except BaseException as exc:
            out = [f"import {type(exc).__name__}"] * len(probes)
        else:
            for probe in probes:
                try:
                    out.append(short(plain(eval(probe, dict(scope)))))
                except BaseException as exc:
                    out.append(f"raises {type(exc).__name__}")
    print("\n" + json.dumps(out), flush=True)
    os._exit(0)


def version(folder, path, count):
    command = [sys.executable, "-B", "-W", "ignore", os.path.abspath(__file__), "one", path]
    env = {**os.environ, "PYTHONHASHSEED": "0", "PYTHONPATH": folder}
    try:
        done = subprocess.run(
            command, capture_output=True, text=True, timeout=LIMIT, cwd=folder, env=env
        )
        found = json.loads(done.stdout.splitlines()[-1])
        if isinstance(found, list) and len(found) == count:
            return found
    except (subprocess.TimeoutExpired, IndexError, ValueError):
        pass
    return ["no answer"] * count


if __name__ == "__main__":
    path = os.path.abspath(sys.argv[2])
    probes = json.load(open(path))
    if sys.argv[1] == "one":
        sys.path.insert(0, os.getcwd())
        one(probes)
    folders = sorted(
        (f for f in os.listdir(".") if re.fullmatch(r"c\d+", f)), key=lambda f: int(f[1:])
    )
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        rows = list(pool.map(lambda f: version(os.path.abspath(f), path, len(probes)), folders))
    # Most results repeat, so each is sent once and then named by its number.
    seen = list(dict.fromkeys(value for row in rows for value in row))
    place = {value: i for i, value in enumerate(seen)}
    table = {"seen": seen, "rows": [[place[value] for value in row] for row in rows]}
    print(f"\n{sys.argv[1]}{json.dumps(table, separators=(',', ':'))}", flush=True)
