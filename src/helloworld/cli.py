"""The `helloworld` command."""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

from . import __version__, bench, sandbox
from .adapter import Adapter, Settings, examples, tune
from .cards import CardError, Library, lint
from .chat import Chat, talk
from .checks import program_output, python_tests
from .errors import diagnose
from .loop import Outcome, build_messages, solve
from .models import OLLAMA, ModelError, api_key, choose, connect, plain, root, servers
from .monitor import Monitor
from .monitor import report as report_usage
from .search import Index
from .serve import serve
from .verify import add_output, record, verify
from .vote import FIRST, MOST, agree

MODEL = "the default is $HELLOWORLD_MODEL, or the only model you have"
URL = "model server; the default is $HELLOWORLD_URL, or the first one running that has the model"


def tries(text: str) -> int:
    if not FIRST <= int(text) <= 48:
        raise argparse.ArgumentTypeError(f"use a number from {FIRST} to 48")
    return int(text)


def cmd_guides(args, library: Library) -> int:
    for guide in library.guides.values():
        cards = [c for c in library.cards.values() if c.guide == guide.id]
        checked = sum(library.is_verified(c) for c in cards)
        print(f"{guide.id:<12} {guide.name:<12} {len(cards):>3} cards, {checked} verified")
    return 0


def cmd_learn(args, library: Library) -> int:
    print(library.learn(args.guide, args.step, args.budget))
    return 0


def cmd_search(args, library: Library) -> int:
    found = Index(library).search(" ".join(args.query), args.guide, args.limit)
    for card in found:
        print(f"{card.id:<34} {card.title}  (~{card.tokens} tokens)")
    if not found:
        print("No matching cards.", file=sys.stderr)
    return 0 if found else 1


def cmd_show(args, library: Library) -> int:
    card = library.cards.get(args.card)
    if card is None:
        raise KeyError(f"No card '{args.card}'. Try: helloworld search ...")
    print(card.render())
    state = "example verified in the sandbox" if library.is_verified(card) else "not verified"
    print(f"Source: {card.source}\nStatus: {state}")
    return 0


def cmd_diagnose(args, library: Library) -> int:
    text = Path(args.file).read_text(encoding="utf-8") if args.file else sys.stdin.read()
    guide = library.guide(args.guide).id if args.guide else None
    found = diagnose(text, guide)
    if args.json:
        print(json.dumps(found.as_dict(), indent=2, ensure_ascii=False))
    else:
        print(f"{found.category}: {found.message}\n{found.advice}")
    return 0


def cmd_run(args, library: Library) -> int:
    guide = library.guide(args.guide)
    result = sandbox.run(guide, {guide.file: Path(args.file).read_text(encoding="utf-8")})
    sys.stdout.write(result.stdout)
    sys.stderr.write(result.stderr)
    if result.timed_out:
        print(f"Stopped after {guide.timeout} seconds.", file=sys.stderr)
    return 0 if result.success else 1


def cmd_check(args, library: Library) -> int:
    problems = lint(library)
    for problem in problems:
        print(problem)
    print(f"{len(library.cards)} cards checked, {len(problems)} problems")
    return 1 if problems else 0


def cmd_verify(args, library: Library) -> int:
    cards = [
        c
        for c in library.cards.values()
        if (not args.only or any(c.id == x or c.guide == x for x in args.only))
        and not (args.changed and library.is_verified(c))
    ]
    if args.only and not cards and not args.changed:
        raise KeyError(f"Nothing matches {', '.join(args.only)}")
    passed, failed = [], 0
    for v in verify(library, cards, args.jobs):
        if v.ok:
            passed.append(v.card)
            print(f"ok    {v.card.id}")
        elif args.write and v.card.expected is None and v.reason.startswith("no "):
            add_output(v.card, v.actual)
            print(f"wrote {v.card.id}: read the output, then verify again\n{v.actual}")
        else:
            failed += 1
            print(f"FAIL  {v.card.id}: {v.reason}")
            if v.actual:
                print(f"--- actual output\n{v.actual.rstrip()}\n---")
    if args.write:
        record(library, passed)
    print(f"{len(passed)} of {len(cards)} verified")
    return 1 if failed else 0


def adapter_for(args, library: Library) -> Adapter:
    return Adapter(library, Settings.load(Path(args.adapter)) if args.adapter else None)


def report(outcome: Outcome) -> None:
    tried = len(outcome.attempts)
    if any(a.passed is not None for a in outcome.attempts):
        good = sum(bool(a.passed) for a in outcome.attempts)
        print(f"{good} of {tried} answers passed your examples", file=sys.stderr)
    if outcome.agreement is None:
        print("Nothing to compare the answers on, so there was no vote", file=sys.stderr)
    else:
        print(
            f"Kept answer {outcome.attempts.index(outcome.chosen) + 1} of {tried}: "
            f"{outcome.agreement:.0%} agreement on {outcome.probes} inputs",
            file=sys.stderr,
        )


def _text_or_file(given: str) -> str:
    try:
        return Path(given).read_text(encoding="utf-8")
    except (OSError, ValueError):  # not a file, or too long to be a file name
        return given


def cmd_solve(args, library: Library) -> int:
    guide = library.guide(args.guide)
    task = _text_or_file(args.task)
    if args.vote:
        if guide.fence != "python":
            raise ValueError("--vote works with Python functions for now")
        tests = Path(args.tests).read_text(encoding="utf-8") if args.tests else examples(task)
        check = python_tests(guide, tests) if tests else None
    elif args.tests:
        if guide.fence != "python":
            raise ValueError("--tests works with Python guides; use --expect for other languages")
        tests = Path(args.tests).read_text(encoding="utf-8")
        check = python_tests(guide, tests)
        task += (
            "\n\nWrite the complete contents of `solution.py`. It must pass these tests:\n\n"
            f"```python\n{tests}\n```"
        )
    else:
        expected = Path(args.expect).read_text(encoding="utf-8") if args.expect else None
        check = program_output(guide, expected)
        task += f"\n\nWrite one complete program, `{guide.file}`, that prints its result."
        if expected:
            task += f" It must print exactly:\n\n```\n{expected}\n```"
    adapter = adapter_for(args, library)
    cards = adapter.choose(args.task, guide)
    print(f"Cards: {', '.join(c.id for c in cards) or 'none'}", file=sys.stderr)
    model, messages = connect(args.model, args.url), build_messages(task, guide, library, cards)
    if args.vote:
        outcome = agree(model, messages, task, guide, check, tests, most=args.tries)
        report(outcome)
        print(plain(outcome.code))
        return 0 if outcome.passed is not False else 1
    outcome = solve(
        model,
        messages,
        check,
        attempts=args.attempts,
        feedback=adapter.settings.show_errors,
    )
    for number, attempt in enumerate(outcome.attempts, 1):
        note = "passed" if attempt.passed else f"failed\n{attempt.feedback}"
        print(f"Attempt {number}: {note}", file=sys.stderr)
    print(plain(outcome.code))
    return 0 if outcome.passed else 1


def cmd_bench(args, library: Library) -> int:
    if args.action == "compare":
        print(bench.compare(bench.read(Path(args.before)), bench.read(Path(args.after))))
        return 0
    if args.action == "report":
        summaries = [bench.summarize(bench.read(Path(p))) for p in args.files]
        if args.json:
            print(json.dumps(summaries, indent=1))
        else:
            print("\n".join(bench.to_markdown(s) for s in summaries))
        return 0
    tasks = bench.load_tasks(Path(args.tasks), args.show_tests)
    if args.action == "validate":
        bad = 0
        for task, problem in bench.validate(tasks, library, args.jobs):
            bad += bool(problem)
            print(f"{'FAIL' if problem else 'ok  '}  {task.id} {problem}")
        print(f"{len(tasks) - bad} of {len(tasks)} tasks are sound")
        return 1 if bad else 0
    if args.half:
        tasks = bench.halves(tasks)[args.half == "exam"]
    if args.only:
        tasks = [t for t in tasks if t.id in args.only]
        if not tasks:
            raise KeyError(f"No task named {', '.join(args.only)}")
    model = connect(args.model, args.url)
    name = model.model.replace("/", "_").replace(":", "-")
    out = Path(args.out or f"benchmarks/results/{name}.jsonl")
    settings = Settings.load(Path(args.adapter)) if args.adapter else None
    bench.run(
        model,
        tasks,
        library,
        out,
        args.repeats,
        args.jobs,
        settings,
        say,
        args.tries,
        tuple(args.conditions),
    )
    print(bench.to_markdown(bench.summarize(bench.read(out))))
    return 0


def say(line: str) -> None:
    print(line, flush=True)


def cmd_tune(args, library: Library) -> int:
    tasks = bench.halves(bench.load_tasks(Path(args.tasks)))[0]
    model = connect(args.model, args.url)
    settings = tune(model, tasks, library, args.repeats, args.jobs, say)
    out = Path(args.out or f"adapters/{model.model.replace('/', '_').replace(':', '-')}.json")
    settings.save(out)
    for option in settings.evidence["options"]:
        print(
            f"{option['cards']} cards at relevance {option['relevant']}: "
            f"{option['tests_passed']:.0%} of tests, {option['tokens']} tokens"
        )
    print(f"Saved {out}. Use it with: helloworld serve --adapter {out}")
    return 0


def cmd_stats(args, library: Library) -> int:
    summary = Monitor().summary()
    print(json.dumps(summary, indent=2) if args.json else report_usage(summary))
    return 0


def cmd_models(args, library: Library) -> int:
    found = servers(args.url)
    for server in found:
        print(f"{server.name}  {server.url}")
        print("\n".join(f"  {name}" for name in server.models) or "  no models yet")
    if not found:
        choose(None, args.url)  # explains what to do
    try:
        print(f"\nDefault: {choose(None, args.url)[0]}")
    except ModelError:
        print("\nPick one for this terminal: export HELLOWORLD_MODEL=NAME")
    return 0


def cmd_chat(args, library: Library) -> int:
    name, server = choose(args.model, args.url)
    adapter = adapter_for(args, library)
    chat = Chat(
        adapter, server.url, name, not args.no_vote, args.tries, Monitor(), api_key(server.named)
    )
    try:
        talk(chat, server.name)
    finally:
        chat.close()
    return 0


def upstream(given: str | None) -> tuple[str, bool]:
    """The model server to stand in front of, and whether the user named it."""
    if given := given or os.environ.get("HELLOWORLD_URL"):
        return root(given), True
    found = servers()
    if not found:
        print("No model server is running yet. Expecting Ollama.", file=sys.stderr)
        return root(os.environ.get("HELLOWORLD_OLLAMA_URL", OLLAMA)), False
    others = ", ".join(f"{s.name} ({s.url})" for s in found[1:])
    print(f"Using {found[0].name} at {found[0].url}", flush=True)
    if others:
        print(f"Also running: {others}. Choose with --upstream.", flush=True)
    print("If it needs a key, give its address with --upstream.", flush=True)
    return found[0].url, False


def cmd_serve(args, library: Library) -> int:
    url, named = upstream(args.upstream)
    serve(
        adapter_for(args, library),
        url,
        args.host,
        args.port,
        args.check,
        args.vote,
        not args.no_log,
        args.tries,
        named,
    )
    return 0


def cmd_mcp(args, library: Library) -> int:
    try:
        from .mcp_server import build_server
    except ImportError as exc:
        raise ValueError("Install the MCP extra: pip install 'helloworld-ai[mcp]'") from exc
    build_server(library).run(args.transport)
    return 0


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(prog="helloworld", description=__doc__)
    root.add_argument("--version", action="version", version=__version__)
    sub = root.add_subparsers(dest="command", required=True)

    def add(name: str, func, text: str) -> argparse.ArgumentParser:
        command = sub.add_parser(name, help=text, description=text)
        command.set_defaults(func=func)
        return command

    p = add("chat", cmd_chat, "Talk to a local model, with better answers for code")
    p.add_argument("-m", "--model", help=MODEL)
    p.add_argument("--url", help=URL)
    p.add_argument("--adapter", help="settings file made by helloworld tune")
    p.add_argument("--no-vote", action="store_true", help="faster: one answer, not several")
    p.add_argument("--tries", type=tries, default=MOST, help="most answers per vote (4 to 48)")
    p = add("models", cmd_models, "List the local models it can find")
    p.add_argument("--url", help=URL)
    add("guides", cmd_guides, "List languages and frameworks")
    p = add("learn", cmd_learn, "Print a short course to give to a model")
    p.add_argument("guide")
    p.add_argument("--step", type=int, help="print only this step")
    p.add_argument("--budget", type=int, default=2000, help="token limit (default 2000)")
    p = add("search", cmd_search, "Search the cards")
    p.add_argument("query", nargs="+")
    p.add_argument("-g", "--guide")
    p.add_argument("-n", "--limit", type=int, default=5)
    p = add("show", cmd_show, "Print one card")
    p.add_argument("card", help="for example python/batched")
    p = add("diagnose", cmd_diagnose, "Explain an error from a file or standard input")
    p.add_argument("file", nargs="?")
    p.add_argument("-g", "--guide")
    p.add_argument("--json", action="store_true")
    p = add("run", cmd_run, "Run a program in the sandbox")
    p.add_argument("guide")
    p.add_argument("file")
    p = add("solve", cmd_solve, "Let a local model write, run and repair code")
    p.add_argument("task", help="the task, or a file that contains it")
    p.add_argument("-m", "--model", help=MODEL)
    p.add_argument("-g", "--guide", default="python")
    p.add_argument("--url", help=URL)
    p.add_argument("--adapter", help="settings file made by helloworld tune")
    p.add_argument("--attempts", type=int, default=4)
    p.add_argument(
        "--vote",
        action="store_true",
        help="write several answers, run them all and keep the one most agree with (Python)",
    )
    p.add_argument("--tries", type=tries, default=MOST, help="most answers per vote (4 to 48)")
    goal = p.add_mutually_exclusive_group()
    goal.add_argument("--tests", help="Python file of test_* functions that import solution")
    goal.add_argument("--expect", help="file with the exact output the program must print")
    add("check", cmd_check, "Check card format (fast, no Docker)")
    p = add("verify", cmd_verify, "Run card examples and compare their output")
    p.add_argument("only", nargs="*", help="card or guide ids (default: all)")
    p.add_argument("--changed", action="store_true", help="skip cards already verified")
    p.add_argument("--write", action="store_true", help="fill in missing output, save the ledger")
    p.add_argument("-j", "--jobs", type=int, default=3)
    p = add("bench", cmd_bench, "Measure whether HelloWorld helps a model")
    actions = p.add_subparsers(dest="action", required=True)
    for name, text in (("run", "Benchmark a model"), ("validate", "Check that tasks are sound")):
        a = actions.add_parser(name, help=text)
        a.add_argument("--tasks", default="benchmarks/tasks")
        a.add_argument(
            "--show-tests",
            action="store_true",
            help="MBPP+ only: ask as in the MBPP paper, with its three tests in the question",
        )
        a.add_argument("-j", "--jobs", type=int, default=1 if name == "run" else 3)
        if name == "run":
            a.add_argument("-m", "--model", help=MODEL)
            a.add_argument("--url", help=URL)
            a.add_argument("--repeats", type=int, default=3)
            a.add_argument("--adapter", help="settings file made by helloworld tune")
            a.add_argument("--half", choices=["practice", "exam"], help="use only this half")
            a.add_argument("--only", nargs="*", help="task ids")
            a.add_argument("--tries", type=tries, default=MOST, help="most answers per vote")
            a.add_argument("--conditions", nargs="*", default=[], choices=list(bench.CONDITIONS))
            a.add_argument("--out")
    a = actions.add_parser("compare", help="Show what a change did, from two result files")
    a.add_argument("before")
    a.add_argument("after")
    a = actions.add_parser("report", help="Summarise result files")
    a.add_argument("files", nargs="+")
    a.add_argument("--json", action="store_true")
    p = add("tune", cmd_tune, "Learn which cards help one model, without training it")
    p.add_argument("-m", "--model", help=MODEL)
    p.add_argument("--url", help=URL)
    p.add_argument("--tasks", default="benchmarks/tasks")
    p.add_argument("--repeats", type=int, default=2)
    p.add_argument("-j", "--jobs", type=int, default=1)
    p.add_argument("--out")
    p = add("serve", cmd_serve, "Put the adapter between any app and a local model")
    p.add_argument("--upstream", help="model server; the default is the first one running")
    p.add_argument("--adapter", help="settings file made by helloworld tune")
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=11435)
    p.add_argument(
        "--check",
        action="store_true",
        help="run examples found in the request in the sandbox and let the model fix failures",
    )
    p.add_argument(
        "--vote",
        action="store_true",
        help="answer Python function requests several times and keep the answer most agree with",
    )
    p.add_argument("--tries", type=tries, default=MOST, help="most answers per vote (4 to 48)")
    p.add_argument("--no-log", action="store_true", help="do not keep usage numbers on disk")
    p = add("stats", cmd_stats, "Show how the adapter has been used on this computer")
    p.add_argument("--json", action="store_true")
    p = add("mcp", cmd_mcp, "Start the MCP server")
    p.add_argument("--transport", choices=["stdio", "streamable-http"], default="stdio")
    return root


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    try:
        return args.func(args, Library())
    except KeyError as exc:
        print(plain(f"error: {exc.args[0]}", sys.stderr), file=sys.stderr)
    except (CardError, ModelError, sandbox.SandboxError, ValueError, OSError) as exc:
        print(plain(f"error: {exc}", sys.stderr), file=sys.stderr)
    except KeyboardInterrupt:
        return 130
    return 2


if __name__ == "__main__":
    sys.exit(main())
