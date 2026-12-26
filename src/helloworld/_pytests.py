"""Runs inside the sandbox: execute test_* functions and report results as JSON.

usage: python _pytests.py TOKEN test_file.py
The last line starts with TOKEN, so code that exits early cannot look like a pass.
"""

import ast
import json
import sys
import traceback


def short(value):
    text = repr(value)
    return text if len(text) <= 200 else text[:200] + "..."


def explain(exc, path, source):
    frames = traceback.extract_tb(exc.__traceback__)
    lines = ["".join(traceback.format_exception_only(exc)).strip()]
    here = [f for f in frames if f.filename == path]
    inside = [f for f in frames if f.filename.endswith("solution.py")]
    if here:
        lines.append(f"test line: {here[-1].line}")
    if inside:
        lines.append(f"your line {inside[-1].lineno}: {inside[-1].line}")
    if isinstance(exc, AssertionError) and here and not inside:
        tb = exc.__traceback__
        while tb.tb_next:
            tb = tb.tb_next
        for node in ast.walk(ast.parse(source)):
            if (
                isinstance(node, ast.Assert)
                and node.lineno <= tb.tb_lineno <= node.end_lineno
                and isinstance(node.test, ast.Compare)
                and len(node.test.ops) == 1
            ):
                scope = {**tb.tb_frame.f_globals, **tb.tb_frame.f_locals}
                try:
                    got = eval(compile(ast.Expression(node.test.left), "got", "eval"), scope)
                    want = eval(
                        compile(ast.Expression(node.test.comparators[0]), "want", "eval"), scope
                    )
                    lines.append(f"got: {short(got)}\nexpected: {short(want)}")
                except Exception:
                    pass
    return "\n".join(lines)


def main():
    token, path = sys.argv[1], sys.argv[2]
    source = open(path).read()
    report = {"passed": 0, "failures": []}
    scope = {"__name__": "tests"}
    try:
        exec(compile(source, path, "exec"), scope)
    except BaseException as exc:
        report["failures"].append(["import", explain(exc, path, source)])
    else:
        for name, test in list(scope.items()):
            # Not those of the solution, which may have such a name too.
            mine = getattr(test, "__module__", "") == "tests"
            if name.startswith("test_") and callable(test) and mine:
                try:
                    test()
                    report["passed"] += 1
                except BaseException as exc:
                    report["failures"].append([name, explain(exc, path, source)])
    print(f"\n{token}{json.dumps(report)}", flush=True)


if __name__ == "__main__":
    sys.path.insert(0, "/work")
    main()
