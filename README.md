# HelloWorld

**Make the small AI model on your own machine better at code, without training it.**

A small model often knows the right answer but does not give it first. HelloWorld sits between your app and the model. It lets the model write several answers, runs them all in a sandbox, and keeps the one that holds up. When a question needs it, it also adds one short, tested note. The model's weights never change.

On MBPP, a public benchmark by Google, `llama3.2:1b` alone writes code that passes the given tests in **53%** of problems. With HelloWorld, the same model reaches **87%**. On stricter tests that nothing sees in advance, it goes from **41% to 62%**.

**[See the website](https://trishan9.github.io/HelloWorld/)**, with everyone who built this.

- **Voting.** Four to twelve answers, or up to 48 as in the tests below, run on your examples and on new inputs. Wrong programs fail in different ways, so the behaviour most answers share is usually right.
- **An adapter for any local model.** Point your app at it instead of Ollama, LM Studio, llama.cpp or vLLM. It adds nothing when nothing fits.
- **When to use what.** 28 algorithm and data structure cards and 11 machine learning cards, each starting with the signal that should make a model think of it.
- **11 languages and frameworks,** each taught in six short steps, plus recent Python features.
- **Checked by running.** All 126 examples run in a sandbox and must print exactly what the card says.
- **For agents too.** An MCP server, an Agent Skill and a Claude Code plugin.
- **Easy to contribute to.** A card is Markdown. You need no GPU and no AI knowledge.

## Results

<!-- RESULTS -->
| Benchmark | `gemma3:1b` | `llama3.2:1b` | `qwen2.5-coder:1.5b` | `qwen2.5-coder:3b` | `llama3.2:3b` | `qwen3.5:9b` |
|---|---|---|---|---|---|---|
| **MBPP**<br>Basic Python, tests given | 59% → **79%** | 53% → **87%** | 68% → **93%** | 72% → **95%** | 66% → **90%** | 77% alone |
| **MBPP+**<br>Same answers, strict hidden tests | 48% → **62%** | 41% → **62%** | 56% → **70%** | 59% → **76%** | 55% → **71%** | 63% alone |
| **HumanEval**<br>Python functions from a description | 35% → **46%** | 35% → **52%** | 71% → **86%** | 83% → **90%** | 59% → **80%** | 88% alone |
| **HumanEval+**<br>Same answers, strict hidden tests | 32% → **42%** | 31% → **46%** | 68% → **79%** | 78% → **84%** | 55% → **73%** | 84% alone |
<!-- /RESULTS -->

Each cell is the model alone, then the same model with HelloWorld. MBPP uses 189 problems that we never tuned on, HumanEval all 164. [Intervals, the simple-retry control and our own harder exam](docs/benchmark.md#all-results).

- **A small model can pass a much bigger one.** On MBPP+, `qwen2.5-coder:3b` with HelloWorld solved 76%. `qwen3.5:9b`, three times its size, solved 63% alone with one try. On HumanEval+ the two were level at 84%.
- **Every model gained on every public benchmark.** On the strict hidden tests, five models gained 14 to 21 points on MBPP+ and 6 to 18 on HumanEval+. No interval includes zero.
- **Why there are two MBPP scores.** Each question includes its tests. The model alone can read them; HelloWorld also runs them, as you would in a project. The strict score uses many more inputs that nothing sees before grading, so it is the harder proof.
- **It is more than trying again.** Simple new tries explain part of the gain. On the strict tests, voting beats them by 5 to 13 points on MBPP+ and 2 to 13 on HumanEval+.
- **A stronger model has less to gain.** On HumanEval+, `qwen2.5-coder:3b` went from 128 to 138 of 164. On the half we did not tune on, it went from 69 to 75 of 82.
- **It cannot add skill the model does not have.** On our own exam, which is much harder, the 3B model solved 1 of 20 tasks with or without HelloWorld. It passed 39% of hidden tests with voting and 32% alone, a gap that could be luck.
- **A stronger model gained more there.** With cards, new tries and its errors shown, `qwen3.5:9b` passed 65% of hidden tests instead of 44%. We have not measured voting on it yet.
- **Cards alone are not proven yet.** They gave the 9B model 3 points, which could be luck. For the 3B model, `helloworld tune` found no clear gain and left them out.
- **There is a cost.** With up to 48 answers, HelloWorld used 11 to 30 times as many tokens, about 4,100 to 12,300 per problem. It suits models on your own machine, where tokens cost only time.

[Method, limits and what went wrong on the way](docs/benchmark.md) · [Every answer the models gave](benchmarks/results)

## Use it with your model

You need [uv](https://docs.astral.sh/uv/), a model server such as [Ollama](https://ollama.com), and Docker for anything that runs code.

```bash
uv tool install git+https://github.com/trishan9/HelloWorld
```

```bash
helloworld serve --check --vote
```

Leave out `--vote` for faster answers. For a very small model, allow more answers, as in our MBPP test (which also had cards [turned off](adapters/voting-only.json)):

```bash
helloworld serve --check --vote --tries 48
```

Now change the model address in your editor or chat app to `http://127.0.0.1:11435/v1`. That is all. [More on the adapter](docs/integrations.md#the-adapter-for-local-models), including how to tune it to your model.

**In Claude Code:**

```text
/plugin marketplace add trishan9/HelloWorld
/plugin install helloworld@helloworld
```

**In the terminal:**

```bash
helloworld learn algorithms
```

```bash
helloworld solve "Print the 10 most common letters in 'hello world'" --guide go --model qwen2.5-coder:3b
```

**Watch it work:** while the adapter runs, open `http://127.0.0.1:11435/helloworld`. It shows requests, agreement and speed. The numbers stay on your computer, and questions and code are never stored.

Other MCP clients, Agent Skills and plain text: [Connect a model or agent](docs/integrations.md).

## What it covers

Algorithms and data structures, machine learning, Python, JavaScript, TypeScript, Go, Rust, Java, C, C++, Ruby, Bash and FastAPI. Your favourite language is missing? [Add it](CONTRIBUTING.md#add-a-language-or-framework).

Here is a complete card, exactly as a model sees it:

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

## How it works

1. **Look up.** Compare the question with every card. Most questions match none, and then nothing is added.
2. **Write.** The model answers with code, with at most a few short cards in front of it.
3. **Run.** With `--check`, the code runs against the examples in the question, in a container with no network and strict limits.
4. **Vote.** With `--vote`, the model writes up to twelve answers, or more with `--tries`. They run on extra inputs too, and you get the one most others agree with. Without it, a failed answer gets up to three new tries.

This is close to retrieval (RAG), with three differences: the notes are tested before they are used, a relevance check decides when to stay quiet, and `helloworld tune` learns from practice tasks which cards help *your* model. It resembles fine-tuning in that it learns from examples with known answers, but it only writes a small settings file.

| Folder | Contents |
|---|---|
| [knowledge/](knowledge) | The cards, language settings and error explanations |
| [adapters/](adapters) | Settings learned for specific models |
| [model/](model) | Our own small model: how to make it, and how it compares with its base |
| [benchmarks/](benchmarks) | 40 original tasks and all published results |
| [src/helloworld/](src/helloworld) | The adapter, command line, sandbox, MCP server and benchmark |
| [skills/](skills) | The same workflow as an Agent Skill |
| [site/](site) | The website |
| [programs/](programs) | Community programs in dozens of languages |

## Contribute

There is something for every level, from a five-minute first program to a new language or a benchmark run on your own model. Start with [CONTRIBUTING.md](CONTRIBUTING.md).

Have you solved a LeetCode, DSA or Kaggle problem? [Teach the technique behind it](CONTRIBUTING.md#add-an-algorithm-or-machine-learning-card), in your own words. When your pull request is merged, your photo joins the website. Each month from January 2027, the top three on the [leaderboard](https://trishan9.github.io/HelloWorld/leaderboard.html) get a tree in Nepal in their name.

Most wanted right now:

- Guides for more languages: Kotlin, Swift, C#, PHP, Lua, Zig, SQL
- Guides for frameworks: React, Express, Django, Spring
- Cards for recent features in languages other than Python
- Benchmark tasks in languages other than Python
- Adapters and benchmark results for other models

## Where it came from

HelloWorld began in 2023 as a collection of "Hello, World!" programs, built by people making some of their first open-source contributions. All of those programs are still here, in [programs/](programs), with their history.

<a href="https://github.com/trishan9/HelloWorld/graphs/contributors"><img src="https://contributors-img.web.app/image?repo=trishan9/HelloWorld" alt="Everyone who has contributed to HelloWorld"></a>

## Licence

[MIT](LICENSE)

<!-- mcp-name: io.github.trishan9/helloworld -->
