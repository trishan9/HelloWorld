# Connect a model or agent

**Start with the adapter.** It is the main way to use HelloWorld, and the one we measure. It works with any model and any app, because the only thing you change is one address. The model does not need to know how to call tools, which many small models do badly.

| You have | Use |
|---|---|
| A local model in any app | [The adapter](#the-adapter-for-local-models) |
| Claude Code | [The plugin](#claude-code) |
| Another agent that supports MCP | [The MCP server](#any-mcp-client) |
| A model that cannot call tools | [`solve`](#models-that-cannot-call-tools) or the adapter |
| No model yet, and a small computer | `ollama pull qwen2.5-coder:1.5b`, the best of the very small models we measured, behind the adapter |
| A wish for shorter answers | [Our own model](../model), equal to that one in accuracy when used alone. With voting, the one above does better |
| Your own prompts or retrieval system | [Plain text](#plain-text) |

## The adapter for local models

The adapter sits between your app and your model server. It reads each request, finds the one or two cards that fit, and adds them to the request. Most requests need none, and then nothing is added.

```bash
uv run helloworld serve
```

Then change one setting in your app, the address of the model server, to `http://127.0.0.1:11435/v1`. Everything else stays the same, including model names and streaming.

| Your model server | Start the adapter with |
|---|---|
| Ollama | `helloworld serve` |
| LM Studio | `helloworld serve --upstream http://localhost:1234` |
| llama.cpp | `helloworld serve --upstream http://localhost:8080` |
| vLLM | `helloworld serve --upstream http://localhost:8000` |

**Let it check answers.** With `--check`, when a Python request contains examples such as `>>> double(2)` followed by `4`, the adapter runs the answer against them in the sandbox. If one fails, the model tries again from the start, up to three times. Set `show_errors` to `true` in the adapter file to show it the error instead. The 3B model we measured did better without. The answer then arrives in one piece instead of streaming. This needs Docker.

**Let it vote.** `--vote` is the strongest setting we have measured. For a request that asks for a Python function, the model writes four answers. HelloWorld runs them on your examples and on extra inputs, and compares what they return. If they already agree, it stops. If not, the model writes up to eight more, and you get the answer that most others agree with. If none passes your examples, some of the new answers are repairs that see the error.

```bash
uv run helloworld serve --check --vote
```

It needs Docker and several times as many tokens, so it suits hard questions better than quick chat. Requests from agents that call tools pass through without a vote. Let your model server handle parallel requests (for Ollama, `OLLAMA_NUM_PARALLEL=4`) and the answers arrive much sooner.

Hard questions for a very small model gain from more answers: `--tries 24` allows up to 24 instead of 12.

**What it can see.** Requests stay on your computer: the adapter only talks to the model server you name, and it refuses requests that come from other machines or web pages. Responses carry an `X-HelloWorld-Cards` header that names the cards used.

### See how it is doing

While the adapter runs, open `http://127.0.0.1:11435/helloworld`. The page shows requests per day, how often answers agreed, how many passed your examples, how long they took, and which cards were used. The same numbers in the terminal:

```bash
uv run helloworld stats
```

They are kept in `~/.helloworld/usage.jsonl`, on your computer only. Questions, code and answers are never written down, and nothing is sent anywhere. The page only opens on the computer that runs the adapter. Use `--no-log` to keep nothing on disk, or `helloworld stats --json` to feed your own monitoring.

### Tune it to your model

```bash
uv run helloworld tune --model qwen2.5-coder:3b
```

This works like fine-tuning in one way: it learns from practice tasks with known answers. It differs in another: the model's weights never change. The model answers 20 practice tasks with and without cards. It starts from no cards and adds them only if the score is clearly better than chance would explain. Cards that lowered the score are left out.

Twenty tasks are few, so check the result below before you rely on it. Our first version of tuning trusted small gains, and a model then [solved fewer problems](benchmark.md#what-we-changed-along-the-way).

The result is a small JSON file in `adapters/`. Use it with:

```bash
uv run helloworld serve --adapter adapters/qwen2.5-coder-3b.json
```

Then check it on the other 20 tasks, which tuning never touches:

```bash
uv run helloworld bench run --model qwen2.5-coder:3b --half exam --adapter adapters/qwen2.5-coder-3b.json
```

## Claude Code

The plugin brings the MCP tools and the skill together. It needs [uv](https://docs.astral.sh/uv/), and Docker to run code.

```text
/plugin marketplace add trishan9/HelloWorld
/plugin install helloworld@helloworld
```

## Any MCP client

Start command, for clients that use a JSON configuration file. Use the full path to your copy of this repository:

```json
{
  "mcpServers": {
    "helloworld": {
      "command": "uv",
      "args": ["run", "--directory", "/path/to/HelloWorld", "--extra", "mcp", "helloworld", "mcp"]
    }
  }
}
```

There are six tools, kept few and short because small models get confused by long tool lists:

| Tool | Purpose |
|---|---|
| `learn_language` | One short step of a language course |
| `search_knowledge` | Find cards by keyword |
| `get_knowledge` | Read one card |
| `analyze_error` | Explain an error and suggest a fix |
| `run_code` | Run a program in the sandbox |
| `run_tests` | Test Python code in the sandbox |

## Models that cannot call tools

Many small models call tools unreliably. `helloworld solve` does the looking up, running and retrying for them; the model only writes code:

```bash
uv run helloworld solve "Print the first 10 prime numbers" --guide go --model qwen2.5-coder:3b
```

Add `--vote` for a Python function. Examples in the task, such as `double(2) == 4`, are then used as tests:

```bash
uv run helloworld solve "Write a Python function double(n). double(2) == 4" --vote --model qwen2.5-coder:3b
```

Give it Python tests to satisfy with `--tests tests.py`, or the exact output to match with `--expect output.txt`. The exit status is 0 only if the check passed. Without either, it only checks that the program compiles and runs, not that the answer is right.

It uses Ollama by default. For llama.cpp, vLLM, LM Studio or any OpenAI-compatible server, add `--url http://localhost:8080/v1`. If the server needs a key, set `HELLOWORLD_API_KEY`.

## Plain text

Print a language course that fits a token budget, and paste it into any system prompt:

```bash
uv run helloworld learn rust --budget 1500
```

The cards are ordinary Markdown in [knowledge/](../knowledge), so you can also load them into your own retrieval system.

## Agent Skills

Copy [skills/helloworld](../skills/helloworld) into your agent's skills folder.
