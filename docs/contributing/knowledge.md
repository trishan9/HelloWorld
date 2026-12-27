# Contribute knowledge

[All the ways to contribute](../../CONTRIBUTING.md)

The [roadmap](https://github.com/trishan9/HelloWorld/issues/365) shows what is needed most. Open issues for this part: [knowledge](https://github.com/trishan9/HelloWorld/issues?q=is%3Aissue+is%3Aopen+label%3Aknowledge).

HelloWorld gives a small model a short note when a question needs one. Those notes are the files in [knowledge/](../../knowledge). You need Docker to run a card's example. You do not need an AI model.

| Folder | What is in it |
|---|---|
| `knowledge/<language>/` | A course of numbered steps, plus cards on newer features |
| `knowledge/algorithms/`, `knowledge/machine-learning/` | Techniques, and the signs that a question needs one |
| `knowledge/errors.yaml` | Error messages and what to do about them |
| `knowledge/verified.json` | Which examples have been run. The tool writes this file; do not edit it by hand |

## Good first tasks

These have no card yet, so you would be the first. Open an issue to say you are taking one, so that two people do not write the same card.

- **Algorithms:** segment tree, Fenwick tree, strongly connected components, minimum spanning tree, A* search, string hashing, sweep over a 2D grid, digit DP
- **Machine learning:** learning-rate warm-up, dropout, batch or layer normalisation, embeddings, beam search, quantisation, LoRA
- **Languages:** C#, Kotlin, Swift, PHP, Lua, Zig, Elixir, Haskell, SQL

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

If models should find the card, add the way people would ask for it to [tests/retrieval.yaml](../../tests/retrieval.yaml).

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

Then write at least six numbered steps. Good ground to cover: values and text, collections, control flow, functions, types or objects, and errors. No Python code is needed. For a framework, add `kind: framework` and a `setup:` line that installs it, as in [knowledge/fastapi/guide.yaml](../../knowledge/fastapi/guide.yaml).

## Explain an error

Add a rule to [knowledge/errors.yaml](../../knowledge/errors.yaml) with a pattern, one or two sentences of advice, and a real example. Put specific rules before general ones. The tests check that every rule matches its own example:

```bash
uv run pytest tests/test_search_and_errors.py
```

## What we look for in review

Is it correct? Would a model know when to use it? Is it short?
