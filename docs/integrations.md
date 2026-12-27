# Connect a model or agent

HelloWorld works with the model you already have. You need [uv](https://docs.astral.sh/uv/), and Docker for anything that runs code.

```bash
uv tool install helloworld-ai
```

| You want to | Use |
|---|---|
| Talk to a local model in the terminal | [`helloworld chat`](#chat-in-the-terminal) |
| Keep your editor or chat app | [The adapter](#the-adapter-for-local-models) |
| Give a coding agent more tools | [The MCP server](#mcp-for-coding-agents), or [the plugin for Claude Code](#claude-code) |
| Solve one task from a script | [`helloworld solve`](#models-that-cannot-call-tools) |
| Try our own model | [wag-kodr](#our-own-model) |
| Use your own prompts or retrieval system | [Plain text](#plain-text) |

**Which one gives better answers?** The first two, because they can vote, and that is what we have measured. The MCP server gives an agent notes and a sandbox, but no voting, and we have not measured its effect.

## Choose your model

See what is running on your computer:

```bash
helloworld models
```

It looks for these, and needs no settings:

| Model server | Looks at |
|---|---|
| Ollama | `http://localhost:11434` |
| LM Studio | `http://localhost:1234`, after you start its server in the Developer tab |
| llama.cpp | `http://localhost:8080` |
| vLLM | `http://localhost:8000` |

These settings choose for you, so you do not have to type them each time. What you type in a command always wins.

| Variable | Meaning | Example |
|---|---|---|
| `HELLOWORLD_MODEL` | Your default model | `qwen2.5-coder:3b` |
| `HELLOWORLD_URL` | A server at another address, with or without `/v1`. Then only this one is used | `http://192.168.1.20:1234/v1` |
| `HELLOWORLD_API_KEY` | Its key, if it needs one. It is sent only to an address you give with `HELLOWORLD_URL` or `--url`, never to a server found by itself. Used by `chat`, `solve`, `models`, `bench` and `tune`; with `serve`, your app sends its own | |

Any server that speaks the OpenAI format works, also a large model on the internet. Then your questions leave your computer, and voting writes several answers, so check the price first. We have measured gains only for small models.

## Chat in the terminal

```bash
helloworld chat --model qwen2.5-coder:3b
```

Without `--model`, it uses your default, or the only model you have. Ask for a Python function and give an example of what it should return, such as `second_largest([4, 9, 9, 2]) == 4`. The model then writes several answers, and you get the one that most agree with. Other questions get one answer, with a fitting note added if there is one.

| Command | What it does |
|---|---|
| `/run` | Runs the last code in the sandbox |
| `/save FILE` | Saves the last code. It never replaces a file |
| `/new` | Forgets the conversation |
| `/exit` | Leaves |

`--no-vote` gives one answer, faster. Your questions are not saved.

## The adapter for local models

The adapter sits between your app and your model server. It reads each request, finds the one or two cards that fit, and adds them to the request. Most requests need none, and then nothing is added.

```bash
helloworld serve
```

It stands in front of the first model server that is running. If you have several, or yours needs a key, choose it with `--upstream http://localhost:1234`. Keys from your app are passed on only to an address you give.

Then change one setting in your app, the address of the model server, and leave the rest as it was:

| Your app speaks | New address |
|---|---|
| The OpenAI format (most editors and chat apps) | `http://127.0.0.1:11435/v1` |
| The Ollama format | `http://127.0.0.1:11435` |

The setting is usually called *base URL*, *API base* or *endpoint*. If the app insists on a key, any text will do for a local model. Model names and streaming stay the same.

**Let it check answers.** With `--check`, when a Python request contains examples such as `>>> double(2)` followed by `4`, the adapter runs the answer against them in the sandbox. If one fails, the model tries again from the start, up to three times. Set `show_errors` to `true` in the adapter file to show it the error instead. The 3B model we measured did better without. The answer then arrives in one piece instead of streaming. This needs Docker.

**Let it vote.** `--vote` is the strongest setting we have measured. For a request that asks for a Python function, the model writes four answers. HelloWorld runs them on your examples and on extra inputs, and compares what they return. If they already agree, it stops. If not, the model writes up to eight more, and you get the answer that most others agree with. If none passes your examples, some of the new answers are repairs that see the error.

```bash
helloworld serve --check --vote
```

It needs Docker and several times as many tokens, so it suits hard questions better than quick chat. Requests from agents that call tools pass through without a vote. Let your model server handle parallel requests (for Ollama, `OLLAMA_NUM_PARALLEL=4`) and the answers arrive much sooner.

Hard questions for a very small model gain from more answers: `--tries 24` allows up to 24 instead of 12.

**What it can see.** Requests stay on your computer: the adapter only talks to the model server you name, and it refuses requests that come from other machines or web pages. Responses carry an `X-HelloWorld-Cards` header that names the cards used.

### See how it is doing

While the adapter runs, open `http://127.0.0.1:11435/helloworld`. The page shows requests per day, how often answers agreed, how many passed your examples, how long they took, and which cards were used. The same numbers in the terminal:

```bash
helloworld stats
```

They are kept in `~/.helloworld/usage.jsonl`, on your computer only. Questions, code and answers are never written down, and nothing is sent anywhere. The page only opens on the computer that runs the adapter. Use `--no-log` to keep nothing on disk, or `helloworld stats --json` to feed your own monitoring.

### Tune it to your model

The practice tasks are in this repository, so run these commands in [a copy of it](../CONTRIBUTING.md#set-up).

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

## Our own model

[wag-kodr](../model) is a 1.5B coding model that gives shorter answers than its base model, with no clear change in accuracy. Voting helps it less than it helps `qwen2.5-coder:3b`, so use that one if correct code matters most.

```bash
ollama pull trishan9/wag-kodr
```

```bash
helloworld chat --model trishan9/wag-kodr
```

In LM Studio, search for `trishan9/wag-kodr`, download it and start the server. `helloworld models` then shows the name to use. [More ways to run it](../model/README.md#use-it).

## Claude Code

The plugin brings the MCP tools and the skill together. It needs [uv](https://docs.astral.sh/uv/), and Docker to run code.

```text
/plugin marketplace add trishan9/HelloWorld
/plugin install helloworld@helloworld
```

## MCP for coding agents

The server is in the [MCP registry](https://registry.modelcontextprotocol.io/v0/servers?search=io.github.trishan9/helloworld) as `io.github.trishan9/helloworld`. You do not have to install anything first except uv.

**Cursor** (`~/.cursor/mcp.json`), **Gemini CLI** (`~/.gemini/settings.json`), **LM Studio** (`mcp.json`, opened from its Program tab) and most other apps:

```json
{
  "mcpServers": {
    "helloworld": {
      "command": "uvx",
      "args": ["--from", "helloworld-ai[mcp]", "helloworld", "mcp"]
    }
  }
}
```

**VS Code** (`.vscode/mcp.json`):

```json
{
  "servers": {
    "helloworld": {
      "type": "stdio",
      "command": "uvx",
      "args": ["--from", "helloworld-ai[mcp]", "helloworld", "mcp"]
    }
  }
}
```

**Codex** (`~/.codex/config.toml`):

```toml
[mcp_servers.helloworld]
command = "uvx"
args = ["--from", "helloworld-ai[mcp]", "helloworld", "mcp"]
```

If the file already has other servers, add only the `helloworld` part.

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
helloworld solve "Print the first 10 prime numbers" --guide go --model qwen2.5-coder:3b
```

Add `--vote` for a Python function. Examples in the task, such as `double(2) == 4`, are then used as tests:

```bash
helloworld solve "Write a Python function double(n). double(2) == 4" --vote --model qwen2.5-coder:3b
```

Give it Python tests to satisfy with `--tests tests.py`, or the exact output to match with `--expect output.txt`. The exit status is 0 only if the check passed. Without either, it only checks that the program compiles and runs, not that the answer is right.

It finds your model in the same way as the other commands ([how](#choose-your-model)).

## Plain text

Print a language course that fits a token budget, and paste it into any system prompt:

```bash
helloworld learn rust --budget 1500
```

The cards are ordinary Markdown in [knowledge/](../knowledge), so you can also load them into your own retrieval system.

## Agent Skills

The skill tells an agent when to look something up and how to test its code. It is one file, and it needs the `helloworld` command. For Claude Code without the plugin:

```bash
mkdir -p ~/.claude/skills/helloworld && curl -fsSL https://raw.githubusercontent.com/trishan9/HelloWorld/main/skills/helloworld/SKILL.md -o ~/.claude/skills/helloworld/SKILL.md
```

For other agents, put the same file in their skills folder.
