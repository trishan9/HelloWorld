# Contributing

Everyone is welcome, including first-time contributors. You do not need a GPU or a local AI model. Pick whichever of these suits you:

| I want to... | Where | Time | Needs |
|---|---|---|---|
| Add a small program in any language | `programs/` | 5 minutes | nothing |
| Teach a language feature or library | `knowledge/<guide>/` | 20 minutes | Docker |
| Explain an algorithm or data structure | `knowledge/algorithms/` | 30 minutes | Docker |
| Explain a machine learning technique | `knowledge/machine-learning/` | 30 minutes | Docker |
| Add a new language or framework | `knowledge/<new guide>/` | 1-2 hours | Docker |
| Explain a common error | `knowledge/errors.yaml` | 10 minutes | nothing |
| Add a benchmark task | `benchmarks/tasks/` | 1 hour | Docker |
| Share an adapter for a model | `adapters/` | 30 minutes, unattended | Docker, a local model |
| Improve how answers are checked and chosen | `src/helloworld/vote.py` | open-ended | Docker, a local model |
| Benchmark a model | `benchmarks/results/` | 1-3 hours, unattended | Docker, a local model |

## Your first pull request

You can do this in the browser, with nothing installed:

1. Open [programs/](programs) and choose **Add file > Create new file**.
2. Name it `<Language>/<your-program>`, for example `Lua/hello.lua`, and write a small program that you like.
3. Choose **Commit changes**, then **Propose changes**, then **Create pull request**.

That is all. Once it is merged and GitHub counts you as a contributor, your photo appears on the [website](https://trishan9.github.io/HelloWorld/), and pointing at it opens your program in the editor there.

**Looking for something bigger?** These have no card yet, so you would be the first:

- **Algorithms:** segment tree, Fenwick tree, strongly connected components, minimum spanning tree, A* search, string hashing, sweep over a 2D grid, digit DP
- **Machine learning:** learning-rate warm-up, dropout, batch or layer normalisation, embeddings, beam search, quantisation, LoRA
- **Languages:** C#, Kotlin, Swift, PHP, Lua, Zig, Elixir, Haskell, SQL
- **Engine:** voting for languages other than Python, more servers tested, more models measured

Open an issue to say you are taking one, so that two people do not write the same card.

## Points, perks and trees

Every merged pull request is worth 10 points on the [leaderboard](https://trishan9.github.io/HelloWorld/leaderboard.html), and every review of someone else's merged pull request is worth 5. A card, a fix and a benchmark result all count the same.

From January 2027, the top three of each month get a tree planted in Nepal in their name, a card of it by email, and a digital perk. [How it works](community/README.md).

Make each pull request useful on its own. One good card is worth more to everyone than ten that change a space, and those are closed without points.

## Set up

Install [uv](https://docs.astral.sh/uv/) and, for anything that runs code, Docker. Then fork the repository and:

```bash
git clone https://github.com/<your-name>/HelloWorld.git
```

```bash
cd HelloWorld && uv sync
```

```bash
git switch -c my-change
```

## Add a program

Put it in `programs/<Language>/`. It should run on its own, contain no passwords or personal data, and be your own work. File names must differ by more than upper and lower case, because macOS and Windows treat `Hello.go` and `hello.go` as the same file. Do not add compiled files.

## Add a knowledge card

A card teaches **one idea** to a small AI model. It is a Markdown file: a few sentences, one complete program, and the program's exact output.

1. Create `knowledge/<guide>/<topic>.md`:

   ````markdown
   ---
   title: Split an iterable into chunks with itertools.batched
   kind: api
   since: "3.12"
   tags: [itertools, batched, chunk, group]
   source: https://docs.python.org/3/library/itertools.html#itertools.batched
   ---

   `batched(iterable, n)` yields tuples of up to `n` items.

   ```python
   from itertools import batched

   print(list(batched("ABCDE", 2)))
   ```
   ````

2. Run it in the sandbox. This adds the output block for you:

   ```bash
   uv run helloworld verify --changed --write
   ```

3. **Read the output and make sure it is right**, then run the same command again to record the card as verified.
4. Check the format:

   ```bash
   uv run helloworld check
   ```

**What makes a good card**

- It says what models get wrong: the surprising default, the renamed function, the missing `await`.
- It is short. The limit is about 550 tokens; most cards need 150 to 300.
- `tags` hold the words someone would search for.
- `source` links to official documentation. Write in your own words; do not paste from it.
- The output is the same on every run: no times, random numbers or memory addresses.

`kind` is one of `step` (part of the numbered course, which also needs `step: 7` and a file name like `07-topic.md`), `api`, `recipe` or `pitfall`.

## Add an algorithm or machine learning card

Solved a LeetCode, DSA or Kaggle problem and learned a technique from it? Teach the **technique**, not the problem. The aim is that a model recognises when to use it.

These cards need one more line, `when`. It names the signal in a question that should make someone think of this technique:

```yaml
title: Monotonic stack for the next greater item
kind: recipe
when: For each item you need the nearest larger or smaller one to its left or right
```

Then explain, in this order:

1. **The idea** in one or two sentences.
2. **The mistake** people make with it: the wrong loop order, the forgotten base case, the leaked test set.
3. **The cost**, and what to use instead when it does not fit.
4. **A small program** that shows it, including an edge case such as empty input.

Use your own words and your own example. Do not copy problem statements or solutions from LeetCode or other sites: they are protected by copyright. Naming the technique and linking to an open reference is fine.

If models should find the card, add the way people would ask for it to [tests/retrieval.yaml](tests/retrieval.yaml).

## Add a language or framework

Create `knowledge/<name>/guide.yaml`:

```yaml
name: Lua
image: nickblah/lua:5.4   # a public Docker image, official if one exists
file: main.lua            # the file name each example is saved as
run: lua main.lua         # must work offline; only /tmp is writable
fence: lua                # the language name used in Markdown code blocks
aliases: []
```

Then write at least six numbered steps. Good ground to cover: values and text, collections, control flow, functions, types or objects, and errors. No Python code is needed. For a framework, add `kind: framework` and a `setup:` line that installs it, as in [knowledge/fastapi/guide.yaml](knowledge/fastapi/guide.yaml).

## Explain an error

Add a rule to [knowledge/errors.yaml](knowledge/errors.yaml) with a pattern, one or two sentences of advice, and a real example. Put specific rules before general ones. The tests check that every rule matches its own example:

```bash
uv run pytest tests/test_search_and_errors.py
```

## Add a benchmark task

A task is a folder in `benchmarks/tasks/`:

| File | Purpose |
|---|---|
| `task.yaml` | Title, `split` (`general` or `api`), `level` 1-3 and the full requirements |
| `visible_test.py` | One or two example tests that the model sees |
| `hidden_test.py` | The tests that decide the score |
| `reference.py` | Your solution, which must pass both |

Every hidden test must follow from the written requirements, so a careful person could pass without seeing it. Tasks must be original. Do not write cards that give away a task's answer. Then run:

```bash
uv run helloworld bench validate
```

Tasks are Python-only for now. Support for more languages is a welcome contribution; open an issue first.

## Share an adapter

Run `helloworld tune --model <your model>`, then the exam in [docs/integrations.md](docs/integrations.md#tune-it-to-your-model). Commit both the file in `adapters/` and the exam results, even if the adapter learned to add no cards.

## Share benchmark results

See [docs/benchmark.md](docs/benchmark.md). Commit the whole `.jsonl` file, whatever the outcome. Results where HelloWorld does not help are just as useful.

## Change the website

The landing page is in `site/`: plain HTML, CSS and JavaScript, with no packages to install. Its numbers, cards and photos come from this repository, so there is nothing to update by hand.

```bash
uv run python site/build.py && open _site/index.html
```

## Change the Python code

```bash
uv run ruff format && uv run ruff check && uv run pytest
```

Changes to retrieval or prompts should come with before-and-after benchmark results.

## Change how answers are chosen

Voting lives in [src/helloworld/vote.py](src/helloworld/vote.py). Choose settings on the practice half of a benchmark (`--half practice`) and report the other half (`--half exam`). Never tune on tasks you then report.

## Pull requests

Keep each pull request to one topic. AI-assisted work is fine if you have run it, understand it and can answer questions about it. Your contribution is shared under the [MIT licence](LICENSE), and you confirm that you have the right to share it. Everyone follows the [code of conduct](CODE_OF_CONDUCT.md).

After you open it, the checks run by themselves: format, tests, and every card you changed in the sandbox. If one is red, its log says what to fix, and you can push again to the same branch. A maintainer then reads it. For a card they check three things: is it correct, would a model know when to use it, and is it short? If you contribute often and enjoy reviewing, ask to become a maintainer.

Stuck? Open the pull request as a draft and ask there. A half-finished card with a question is welcome.
