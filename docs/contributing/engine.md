# Contribute to the engine

[All the ways to contribute](../../CONTRIBUTING.md)

The [roadmap](https://github.com/trishan9/HelloWorld/issues/365) shows what is needed most. Open issues for this part: [engine](https://github.com/trishan9/HelloWorld/issues?q=is%3Aissue+is%3Aopen+label%3Aengine).

The engine is the Python package in [src/helloworld/](../../src/helloworld). It is about 3,500 lines, and its only required dependency is PyYAML. Most of it can be tested without an AI model.

## What happens to a request

```mermaid
flowchart LR
    app["Your app"] --> serve["serve.py<br>receives the request"]
    serve --> adapter["adapter.py<br>finds the language, examples and cards"]
    adapter --> vote["vote.py<br>asks the model several times"]
    vote --> sandbox["sandbox.py<br>runs every answer in Docker"]
    sandbox --> pick["vote.py<br>picks what most agree on"]
    pick --> app
    pick --> monitor["monitor.py<br>counts, for the dashboard"]
```

With `--check` instead of `--vote`, [loop.py](../../src/helloworld/loop.py) takes the place of `vote.py`: it runs the answer, shows the model its error, and lets it try again. Requests that use tools pass straight through, unchanged.

## Which file does what

| I want to change... | File |
|---|---|
| How answers are chosen, and how many are written | [vote.py](../../src/helloworld/vote.py) |
| How examples are found in a question, and which cards are added | [adapter.py](../../src/helloworld/adapter.py) |
| How cards are searched | [search.py](../../src/helloworld/search.py) |
| How code is run and limited | [sandbox.py](../../src/helloworld/sandbox.py) |
| How an answer is tested | [checks.py](../../src/helloworld/checks.py) |
| Which model servers work | [models.py](../../src/helloworld/models.py), [serve.py](../../src/helloworld/serve.py) |
| The monitoring page | [monitor.py](../../src/helloworld/monitor.py), [dashboard.html](../../src/helloworld/dashboard.html) |
| The tools that AI agents can call | [mcp_server.py](../../src/helloworld/mcp_server.py) |
| The chat in the terminal | [chat.py](../../src/helloworld/chat.py) |
| The commands | [cli.py](../../src/helloworld/cli.py) |

## Good first tasks

- **Find a question it cannot read.** Voting works best when it finds the examples in a question. Write one the way you would ask it, and see whether `examples()` in `adapter.py` finds them. If not, add your question to [tests/test_adapter.py](../../tests/test_adapter.py) and make it pass.
- **Try your model server.** Connect an app that we have not listed in [the integration guide](../integrations.md) and write down what you had to change.
- **Improve the monitoring page.** It is one HTML file with no packages.

## Bigger ideas

- **Voting for another language.** It is Python-only today, because it reads function names and calls with Python's own parser and runs them with [_probe.py](../../src/helloworld/_probe.py). JavaScript would be a good second language.
- **The same score for fewer tokens.** With up to 48 answers, voting uses 11 to 30 times the tokens. Can it stop earlier, or ask better?
- **More varied answers.** Voting fails when most answers share one mistake.

Please open an issue before a bigger change, so we can agree on the shape first.

## Try your change

Without a model, this runs the tests. Those that need Docker are skipped if it is not running:

```bash
uv run pytest
```

With Docker and [Ollama](https://ollama.com), start the engine from your copy:

```bash
uv run helloworld serve --vote
```

Point an app at `http://127.0.0.1:11435/v1`, ask for a function, and watch it at `http://127.0.0.1:11435/helloworld`. For one question, without an app:

```bash
uv run helloworld solve --vote -m llama3.2:1b "Write a Python function second_largest(numbers) that returns the second largest different number. Example: second_largest([4, 9, 9, 2]) == 4"
```

## Rules that matter here

- **A change to voting, search or prompts needs numbers.** Run a benchmark before and after ([how](benchmarks.md#measure-a-change)). Choose settings on the practice half and report the exam half. Never tune on problems you then report.
- **Model code only runs in the sandbox.** No network, a read-only file system and strict limits. A change that loosens any of these needs a very good reason.
- **Questions and code are never stored.** The monitor keeps counts and timings only.
- **If HelloWorld fails, the user still gets the model's own answer** wherever that is possible.
