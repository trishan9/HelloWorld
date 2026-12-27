# For coding agents

HelloWorld makes small AI models better at code. It sits between an app and a local model, runs several answers in a sandbox and returns the one most agree on. People should start with [CONTRIBUTING.md](CONTRIBUTING.md); this page is the short version for tools.

| Folder | What is in it |
|---|---|
| `src/helloworld/` | The engine: voting, search, sandbox, adapter, MCP server, terminal chat |
| `knowledge/` | The cards. Every example is run |
| `benchmarks/` | Tasks, runs and results |
| `model/` | How wag-kodr is trained and published |
| `site/` | The website, built by `site/build.py` |
| `programs/` | Programs by contributors since 2023. Do not tidy, rename or delete them |

## Before you finish

```bash
uv run ruff format && uv run ruff check && uv run helloworld check && uv run pytest
```

`helloworld check` needs Docker. Say so if you could not run it.

## Rules

- Generated code runs only in the sandbox, never directly on the computer.
- Never write a benchmark number by hand or estimate one. Numbers come from the files in `benchmarks/results/`, and a result that did not improve is reported too.
- Never train on HumanEval or MBPP, or copy problems from LeetCode.
- In `README.md`, links start with `https://`, because the text is also shown on PyPI.
- Write in plain English with short sentences.
- One topic for each pull request. A person must understand it and answer questions about it.
