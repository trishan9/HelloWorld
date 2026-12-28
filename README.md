<h1 align="center">
<img src="https://raw.githubusercontent.com/trishan9/HelloWorld/main/docs/images/logo.svg" width="88" height="88" alt=""><br>
HelloWorld
</h1>

<p align="center">
<b>Make small AI models better at code.</b><br>
It lets the model on your own machine try several answers, runs them all, and keeps the one that holds up.
</p>

<p align="center">
<a href="https://github.com/trishan9/HelloWorld/actions/workflows/ci.yml"><img src="https://github.com/trishan9/HelloWorld/actions/workflows/ci.yml/badge.svg?branch=main" alt="Tests"></a>
<a href="https://pypi.org/project/helloworld-ai/"><img src="https://img.shields.io/pypi/v/helloworld-ai?include_prereleases&logo=pypi&logoColor=white&label=PyPI&color=16a35f" alt="Newest version on PyPI"></a>
<a href="https://huggingface.co/trishan9/wag-kodr"><img src="https://img.shields.io/badge/Hugging%20Face-wag--kodr-16a35f?logo=huggingface&logoColor=white" alt="Our model on Hugging Face"></a>
<a href="https://ollama.com/trishan9/wag-kodr"><img src="https://img.shields.io/badge/Ollama-wag--kodr-16a35f?logo=ollama&logoColor=white" alt="Our model on Ollama"></a>
<a href="https://registry.modelcontextprotocol.io/v0/servers?search=io.github.trishan9/helloworld"><img src="https://img.shields.io/badge/MCP-registry-16a35f?logo=modelcontextprotocol&logoColor=white" alt="Listed in the MCP registry"></a>
<a href="https://github.com/trishan9/HelloWorld/blob/main/LICENSE"><img src="https://img.shields.io/badge/licence-MIT-16a35f" alt="MIT licence"></a>
<a href="https://github.com/trishan9/HelloWorld/graphs/contributors"><img src="https://img.shields.io/github/contributors/trishan9/HelloWorld?color=16a35f" alt="Number of contributors"></a>
<a href="https://github.com/trishan9/HelloWorld/stargazers"><img src="https://img.shields.io/github/stars/trishan9/HelloWorld?style=flat&logo=github&color=16a35f" alt="GitHub stars"></a>
</p>

<p align="center">
<a href="https://helloworld.innoxlabs.ai/"><b>Website</b></a> ·
<a href="https://helloworld.innoxlabs.ai/#demo"><b>Demo video</b></a> ·
<a href="https://github.com/trishan9/HelloWorld#quick-start"><b>Quick start</b></a> ·
<a href="https://github.com/trishan9/HelloWorld/blob/main/docs/benchmark.md"><b>Benchmarks</b></a> ·
<a href="https://github.com/trishan9/HelloWorld/blob/main/docs/integrations.md"><b>Docs</b></a> ·
<a href="https://github.com/trishan9/HelloWorld/issues/365"><b>Roadmap</b></a> ·
<a href="https://github.com/trishan9/HelloWorld/blob/main/CONTRIBUTING.md"><b>Contribute</b></a>
</p>

<p align="center"><a href="https://helloworld.innoxlabs.ai/#demo"><img src="https://raw.githubusercontent.com/trishan9/HelloWorld/main/docs/images/screens/demo.webp" width="960" alt="Watch the HelloWorld demo video, 1 minute 31 seconds, with sound and captions"></a></p>

<table align="center">
<tr>
<td align="center" valign="top" width="25%"><h3>41% → 62%</h3>strict MBPP+ score of <code>llama3.2:1b</code><br><sub>same model, with HelloWorld</sub></td>
<td align="center" valign="top" width="25%"><h3>76% vs 63%</h3>a 3B model with HelloWorld against a 9B model alone<br><sub>MBPP+, up to 48 tries against one</sub></td>
<td align="center" valign="top" width="25%"><h3>126</h3>knowledge cards<br><sub>every example run in a sandbox</sub></td>
<td align="center" valign="top" width="25%"><h3>0</h3>training, accounts or cloud services needed<br><sub>it runs on your computer</sub></td>
</tr>
</table>

## Why HelloWorld

- **Small models often know the answer but do not give it first.** So HelloWorld asks for several, runs them, and drops those that fail your examples.
- **It fits what you already use.** Point your app at HelloWorld instead of Ollama, LM Studio, llama.cpp or vLLM. Nothing else changes.
- **It stays quiet when it cannot help.** Notes are added only when they fit the question. Most questions need none.
- **Code stays in a sandbox.** It runs in a container with no network and strict limits, never directly on your computer.
- **It is honest about limits.** It costs more tokens and time, and it cannot add skill a model does not have. [What the numbers do and do not show](https://github.com/trishan9/HelloWorld/blob/main/docs/benchmark.md).

If HelloWorld is useful to you, a star helps other people find it.

## Features

<table>
<tr>
<td width="50%" valign="top"><a href="https://github.com/trishan9/HelloWorld/blob/main/docs/benchmark.md"><img src="https://raw.githubusercontent.com/trishan9/HelloWorld/main/docs/images/screens/vote.webp" width="100%" alt="A recorded run: four answers, one returns 4 and three return 2, so one of the three is picked"></a><br><b>It votes on answers</b><br>The model writes several programs, HelloWorld runs them all, and you get the one most others agree with. In this real run, the first answer was wrong. <a href="https://github.com/trishan9/HelloWorld/blob/main/docs/benchmark.md">How voting works</a></td>
<td width="50%" valign="top"><a href="https://github.com/trishan9/HelloWorld/blob/main/docs/integrations.md#see-how-it-is-doing"><img src="https://raw.githubusercontent.com/trishan9/HelloWorld/main/docs/images/screens/monitor.webp" width="100%" alt="The monitor page after 12 real requests: 96% average agreement"></a><br><b>You can watch it work</b><br>A page on your own computer shows requests, agreement, speed and the cards used. Your questions and code are never stored. <a href="https://github.com/trishan9/HelloWorld/blob/main/docs/integrations.md#see-how-it-is-doing">Monitoring</a></td>
</tr>
<tr>
<td width="50%" valign="top"><a href="https://helloworld.innoxlabs.ai/#cards"><img src="https://raw.githubusercontent.com/trishan9/HelloWorld/main/docs/images/screens/cards.webp" width="100%" alt="The card browser with 28 algorithm cards"></a><br><b>It knows when to use what</b><br>126 short cards on algorithms, machine learning and 11 languages and frameworks. Every example has been run. <a href="https://helloworld.innoxlabs.ai/#cards">Browse the cards</a></td>
<td width="50%" valign="top"><a href="https://github.com/trishan9/HelloWorld/blob/main/docs/integrations.md"><img src="https://raw.githubusercontent.com/trishan9/HelloWorld/main/docs/images/screens/terminal.webp" width="100%" alt="The terminal explaining an ImportError and finding a matching card"></a><br><b>It works in your tools</b><br>A chat in the terminal, an MCP server, an Agent Skill and a Claude Code plugin. It can also explain error messages. <a href="https://github.com/trishan9/HelloWorld/blob/main/docs/integrations.md">Connect it</a></td>
</tr>
<tr>
<td width="50%" valign="top"><a href="https://github.com/trishan9/HelloWorld/blob/main/docs/benchmark.md"><img src="https://raw.githubusercontent.com/trishan9/HelloWorld/main/docs/images/screens/benchmarks.webp" width="100%" alt="The MBPP+ results on the website, with 95% intervals"></a><br><b>It is measured in the open</b><br>Public benchmarks, with the uncertainty and the token cost shown. Every answer is here for you to check. <a href="https://github.com/trishan9/HelloWorld/blob/main/docs/benchmark.md">Method and limits</a></td>
<td width="50%" valign="top"><a href="https://helloworld.innoxlabs.ai/leaderboard.html"><img src="https://raw.githubusercontent.com/trishan9/HelloWorld/main/docs/images/screens/leaderboard.webp" width="100%" alt="The leaderboard with the top three contributors"></a><br><b>It thanks its people</b><br>Each month from January 2027, the top three contributors get a tree in Nepal in their name. <a href="https://helloworld.innoxlabs.ai/leaderboard.html">Leaderboard</a></td>
</tr>
</table>

## Quick start

You need [uv](https://docs.astral.sh/uv/), Docker for running code, and a model on your computer. Any model in Ollama, LM Studio, llama.cpp or vLLM works. No model yet? `ollama pull qwen2.5-coder:3b` is the best small one we have measured.

**1. Install it**

```bash
uv tool install helloworld-ai
```

**2. See which models it finds**

```bash
helloworld models
```

**3. Talk to one**

```bash
helloworld chat --model qwen2.5-coder:3b
```

Ask for a function, with an example of what it should return. HelloWorld writes several answers, runs them, and shows the one that holds up. Type `/run` to run the code or `/save answer.py` to keep it.

To make a model your default, add this line to your shell's settings file:

```bash
export HELLOWORLD_MODEL=qwen2.5-coder:3b
```

## Use it anywhere

| Where you work | What to do |
|---|---|
| **Terminal** | `helloworld chat`, or `helloworld solve "..." --vote` for one task |
| **Editor or chat app** | Run `helloworld serve --check --vote`, then change the app's model address to `http://127.0.0.1:11435/v1` |
| **LM Studio, llama.cpp, vLLM** | Nothing extra: a running server is found by itself |
| **Claude Code** | `/plugin marketplace add trishan9/HelloWorld`, then `/plugin install helloworld@helloworld` |
| **Cursor, VS Code, Codex, Gemini CLI, LM Studio** | [Add the MCP server](https://github.com/trishan9/HelloWorld/blob/main/docs/integrations.md#mcp-for-coding-agents) |
| **Agents with skills** | [Copy one file](https://github.com/trishan9/HelloWorld/blob/main/docs/integrations.md#agent-skills) |
| **A model on another computer** | Set `HELLOWORLD_URL`, and `HELLOWORLD_API_KEY` if it needs one |

While `serve` runs, `http://127.0.0.1:11435/helloworld` shows requests, agreement and speed. The numbers stay on your computer, and questions and code are never stored.

<details>
<summary><b>Faster answers, or more tries for a very small model</b></summary>

For faster answers, leave out `--vote`, or use `helloworld chat --no-vote`. For a very small model, allow more answers, as in our MBPP test (which also had cards [turned off](https://github.com/trishan9/HelloWorld/blob/main/adapters/voting-only.json)):

```bash
helloworld serve --check --vote --tries 48
```

</details>

[Every way to connect, step by step](https://github.com/trishan9/HelloWorld/blob/main/docs/integrations.md)

## Results

<p align="center"><img src="https://raw.githubusercontent.com/trishan9/HelloWorld/main/docs/images/results.svg" width="840" alt="Strict scores of five small models alone and with HelloWorld, and of qwen3.5:9b alone. The table below has every number."></p>

A small model can pass a much bigger one: on MBPP+, `qwen2.5-coder:3b` with HelloWorld solved 76%, and `qwen3.5:9b` alone, with one try, solved 63%. On HumanEval+ the two were level at 84%. The price is 11 to 30 times as many tokens with up to 48 answers.

<details>
<summary><b>Every score</b></summary>

<!-- RESULTS -->
| Benchmark | `gemma3:1b` | `llama3.2:1b` | `qwen2.5-coder:1.5b` | `qwen2.5-coder:3b` | `llama3.2:3b` | `qwen3.5:9b` |
|---|---|---|---|---|---|---|
| **MBPP**<br>Basic Python, tests given | 59% → **79%** | 53% → **87%** | 68% → **93%** | 72% → **95%** | 66% → **90%** | 77% alone |
| **MBPP+**<br>Same answers, strict hidden tests | 48% → **62%** | 41% → **62%** | 56% → **70%** | 59% → **76%** | 55% → **71%** | 63% alone |
| **HumanEval**<br>Python functions from a description | 35% → **46%** | 35% → **52%** | 71% → **86%** | 83% → **90%** | 59% → **80%** | 88% alone |
| **HumanEval+**<br>Same answers, strict hidden tests | 32% → **42%** | 31% → **46%** | 68% → **79%** | 78% → **84%** | 55% → **73%** | 84% alone |
<!-- /RESULTS -->

Each cell is the model alone, then the same model with HelloWorld. MBPP uses 189 problems that we never tuned on, HumanEval all 164. No interval includes zero. [Intervals, the simple-retry control and our own harder exam](https://github.com/trishan9/HelloWorld/blob/main/docs/benchmark.md#all-results).

</details>

<details>
<summary><b>What these numbers do and do not show</b></summary>

- **Why there are two MBPP scores.** Each question includes its tests. The model alone can read them; HelloWorld also runs them, as you would in a project. The strict score uses many more inputs that nothing sees before grading, so it is the harder proof.
- **More answers help. The vote itself may not.** Voting beats up to three simple new tries by 5 to 13 points on MBPP+ and 2 to 13 on HumanEval+, but it also writes more answers. On MBPP+, the vote did no better than a random pick among the answers that pass the examples. [How we checked](https://github.com/trishan9/HelloWorld/blob/main/docs/benchmark.md#does-the-vote-itself-help).
- **A stronger model has less to gain.** On HumanEval+, `qwen2.5-coder:3b` went from 128 to 138 of 164. On the half we did not tune on, it went from 69 to 75 of 82.
- **It cannot add skill the model does not have.** On our own exam, which is much harder, the 3B model solved 1 of 20 tasks with or without HelloWorld. It passed 39% of hidden tests with voting and 32% alone, a gap that could be luck.
- **A stronger model gained more there.** With cards, new tries and its errors shown, `qwen3.5:9b` passed 65% of hidden tests instead of 44%. We have not measured voting on it yet.
- **Cards alone are not proven yet.** They gave the 9B model 3 points, which could be luck. For the 3B model, `helloworld tune` found no clear gain and left them out.

</details>

[Method, limits and what went wrong on the way](https://github.com/trishan9/HelloWorld/blob/main/docs/benchmark.md) · [Every final answer](https://github.com/trishan9/HelloWorld/tree/main/benchmarks/results)

## Our own model: wag-kodr

[wag-kodr](https://github.com/trishan9/HelloWorld/blob/main/model/README.md) is a 1.5B coding model that learned from the answers HelloWorld's voting picked. It writes 30 to 40% fewer tokens than its base model, with no clear change in accuracy.

| Get it from | How |
|---|---|
| [Ollama](https://ollama.com/trishan9/wag-kodr) | `ollama run trishan9/wag-kodr` |
| [Hugging Face](https://huggingface.co/trishan9/wag-kodr) | Full weights, a GGUF file, and the LoRA weights for Apple's MLX |
| LM Studio | Search for `trishan9/wag-kodr` and download it (3.1 GB) |
| In your browser | [Try the online demo](https://huggingface.co/spaces/trishan9/wag-kodr-demo). It gives one answer and does not vote |
| With HelloWorld | `helloworld chat --model trishan9/wag-kodr` |

For the most correct code, use HelloWorld with `qwen2.5-coder:3b`; voting helps our model less.

| One answer, measured with EvalPlus's tool | HumanEval | HumanEval+ | MBPP | MBPP+ |
|---|---|---|---|---|
| wag-kodr, 1.5B | 69.5% | 62.2% | 70.4% | 60.8% |

The training data, the script and the test results are in this repository, so you can train your own or [help make it better](https://github.com/trishan9/HelloWorld/blob/main/docs/contributing/model.md).

## How it works

```text
 your app  ─►  find  ─►  write  ─►  run  ─►  vote  ─►  your app
               cards     answers    sandbox  most agree
```

| Step | What happens |
|---|---|
| **Find** | Compare the question with every card. Most questions match none, and then nothing is added. |
| **Write** | The model answers with code, with at most a few short cards in front of it. |
| **Run** | With `--check`, the code runs against the examples in the question, in the sandbox. |
| **Vote** | With `--vote`, the model writes up to twelve answers, or more with `--tries`. They run on extra inputs too, and you get the one most others agree with. |

[See which file does what](https://github.com/trishan9/HelloWorld/blob/main/docs/contributing/engine.md), if you want to read the code.

<details>
<summary><b>How is this different from RAG or fine-tuning?</b></summary>

This is close to retrieval (RAG), with three differences: the notes are tested before they are used, a relevance check decides when to stay quiet, and `helloworld tune` learns from practice tasks which cards help *your* model. It resembles fine-tuning in that it learns from examples with known answers, but it only writes a small settings file.

</details>

## What it covers

<p align="center">
<a href="https://github.com/trishan9/HelloWorld/tree/main/knowledge/python"><img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python"></a>
<a href="https://github.com/trishan9/HelloWorld/tree/main/knowledge/javascript"><img src="https://img.shields.io/badge/JavaScript-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black" alt="JavaScript"></a>
<a href="https://github.com/trishan9/HelloWorld/tree/main/knowledge/typescript"><img src="https://img.shields.io/badge/TypeScript-3178C6?style=for-the-badge&logo=typescript&logoColor=white" alt="TypeScript"></a>
<a href="https://github.com/trishan9/HelloWorld/tree/main/knowledge/go"><img src="https://img.shields.io/badge/Go-00ADD8?style=for-the-badge&logo=go&logoColor=white" alt="Go"></a>
<a href="https://github.com/trishan9/HelloWorld/tree/main/knowledge/rust"><img src="https://img.shields.io/badge/Rust-B7410E?style=for-the-badge&logo=rust&logoColor=white" alt="Rust"></a>
<a href="https://github.com/trishan9/HelloWorld/tree/main/knowledge/java"><img src="https://img.shields.io/badge/Java-E76F00?style=for-the-badge&logo=openjdk&logoColor=white" alt="Java"></a>
<a href="https://github.com/trishan9/HelloWorld/tree/main/knowledge/c"><img src="https://img.shields.io/badge/C-5C6BC0?style=for-the-badge&logo=c&logoColor=white" alt="C"></a>
<a href="https://github.com/trishan9/HelloWorld/tree/main/knowledge/cpp"><img src="https://img.shields.io/badge/C%2B%2B-00599C?style=for-the-badge&logo=cplusplus&logoColor=white" alt="C++"></a>
<a href="https://github.com/trishan9/HelloWorld/tree/main/knowledge/ruby"><img src="https://img.shields.io/badge/Ruby-CC342D?style=for-the-badge&logo=ruby&logoColor=white" alt="Ruby"></a>
<a href="https://github.com/trishan9/HelloWorld/tree/main/knowledge/bash"><img src="https://img.shields.io/badge/Bash-4EAA25?style=for-the-badge&logo=gnubash&logoColor=white" alt="Bash"></a>
<a href="https://github.com/trishan9/HelloWorld/tree/main/knowledge/fastapi"><img src="https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI"></a>
</p>

Plus [algorithms and data structures](https://github.com/trishan9/HelloWorld/tree/main/knowledge/algorithms) and [machine learning](https://github.com/trishan9/HelloWorld/tree/main/knowledge/machine-learning). Your favourite language is missing? [Add it](https://github.com/trishan9/HelloWorld/blob/main/docs/contributing/knowledge.md#add-a-language-or-framework).

<details>
<summary><b>See a complete card, exactly as a model sees it</b></summary>

````markdown
## Max-heaps with heapq (since 3.14)
The `_max` functions keep the largest item at index 0: `heapify_max`, `heappush_max`,
`heappop_max`, `heappushpop_max`, `heapreplace_max`. No need to negate values. Do not mix
them with the min-heap functions on one list.

```python
import heapq

heap = [3, 8, 5]
heapq.heapify_max(heap)
heapq.heappush_max(heap, 9)
print(heap[0])
print([heapq.heappop_max(heap) for _ in range(len(heap))])
```

Output:
```
9
[9, 8, 5, 3]
```
````

</details>

## Contribute

**Where this is going:** a small model with HelloWorld should one day do coding work that needs a frontier model today. We are not there yet. Every card, checked answer, engine change and benchmark is a step, and changes to answers are measured before they count. The [roadmap](https://github.com/trishan9/HelloWorld/issues/365) lists what is needed most, and [these issues](https://github.com/trishan9/HelloWorld/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22) are good first ones.

You do not need a GPU or any AI knowledge to start. Pick the part you like, and its guide shows you the files, some first tasks and how to test your change:

<table>
<tr>
<td width="33%" valign="top"><img src="https://raw.githubusercontent.com/trishan9/HelloWorld/main/docs/images/icons/play.svg" width="20" height="20" alt=""> <b><a href="https://github.com/trishan9/HelloWorld/blob/main/CONTRIBUTING.md#your-first-pull-request">A small program</a></b><br>In any language. Five minutes, in the browser, nothing to install.</td>
<td width="33%" valign="top"><img src="https://raw.githubusercontent.com/trishan9/HelloWorld/main/docs/images/icons/files.svg" width="20" height="20" alt=""> <b><a href="https://github.com/trishan9/HelloWorld/blob/main/docs/contributing/knowledge.md">Knowledge</a></b><br>A card, a new language, an algorithm, or a clearer error message.</td>
<td width="33%" valign="top"><img src="https://raw.githubusercontent.com/trishan9/HelloWorld/main/docs/images/icons/robot.svg" width="20" height="20" alt=""> <b><a href="https://github.com/trishan9/HelloWorld/blob/main/docs/contributing/model.md">Our model, wag-kodr</a></b><br>Better exercises, checked answers, or a new training run.</td>
</tr>
<tr>
<td width="33%" valign="top"><img src="https://raw.githubusercontent.com/trishan9/HelloWorld/main/docs/images/icons/plug.svg" width="20" height="20" alt=""> <b><a href="https://github.com/trishan9/HelloWorld/blob/main/docs/contributing/engine.md">The engine</a></b><br>Voting, search, the sandbox, and support for more apps and servers.</td>
<td width="33%" valign="top"><img src="https://raw.githubusercontent.com/trishan9/HelloWorld/main/docs/images/icons/chart.svg" width="20" height="20" alt=""> <b><a href="https://github.com/trishan9/HelloWorld/blob/main/docs/contributing/benchmarks.md">Benchmarks</a></b><br>Measure your own model, or write a new task.</td>
<td width="33%" valign="top"><img src="https://raw.githubusercontent.com/trishan9/HelloWorld/main/docs/images/icons/leaf.svg" width="20" height="20" alt=""> <b><a href="https://github.com/trishan9/HelloWorld/blob/main/docs/contributing/website.md">Website and docs</a></b><br>The site, these guides, and the community forest.</td>
</tr>
</table>

Start with [CONTRIBUTING.md](https://github.com/trishan9/HelloWorld/blob/main/CONTRIBUTING.md). When your pull request is merged, your photo joins the website, and pointing at it opens your program. Not sure where to begin? [Ask in Discussions](https://github.com/trishan9/HelloWorld/discussions).

<p align="center"><a href="https://helloworld.innoxlabs.ai/"><img src="https://raw.githubusercontent.com/trishan9/HelloWorld/main/docs/images/screens/hero.webp" width="960" alt="The HelloWorld website, with a code editor showing programs that contributors wrote"></a></p>

<p align="center"><a href="https://github.com/trishan9/HelloWorld/graphs/contributors"><img src="https://contributors-img.web.app/image?repo=trishan9/HelloWorld" alt="Everyone who has contributed to HelloWorld"></a></p>

<p align="center"><sub>HelloWorld began in 2023 as a collection of "Hello, World!" programs by first-time contributors. They are all still here, in <a href="https://github.com/trishan9/HelloWorld/tree/main/programs">programs/</a>.</sub></p>

## Star history

<p align="center"><a href="https://www.star-history.com/#trishan9/HelloWorld&Date"><picture><source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/svg?repos=trishan9%2Fhelloworld&type=Date&theme=dark"><img src="https://api.star-history.com/svg?repos=trishan9%2Fhelloworld&type=Date" width="720" alt="HelloWorld's GitHub stars over time"></picture></a></p>

## Licence

[MIT](https://github.com/trishan9/HelloWorld/blob/main/LICENSE)

<!-- mcp-name: io.github.trishan9/helloworld -->
