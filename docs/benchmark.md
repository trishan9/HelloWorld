# The benchmark

It answers one question: **does HelloWorld help a small model solve more programming tasks, and which part of it helps?**

Results are in the [README](../README.md#results) and, with the final answer to every problem, in [benchmarks/results/](../benchmarks/results).

## All results

Every complete run, with 95% intervals in percentage points. If an interval includes zero, the change could be luck.

<!-- DETAILS -->
| Benchmark (tasks) | Model | Alone | Simple new tries | HelloWorld | Change |
|---|---|---|---|---|---|
| MBPP (189) | `gemma3:1b` | 59% | 64% | **79%** | +20 (+14 to +25) |
| MBPP (189) | `llama3.2:1b` | 53% | 66% | **87%** | +34 (+28 to +40) |
| MBPP (189) | `qwen2.5-coder:1.5b` | 68% | 83% | **93%** | +25 (+20 to +32) |
| MBPP (189) | `qwen2.5-coder:3b` | 72% | 81% | **95%** | +23 (+17 to +30) |
| MBPP (189) | `llama3.2:3b` | 66% | 71% | **90%** | +24 (+19 to +31) |
| MBPP (189) | `qwen3.5:9b` | 77% | not measured | not measured |  |
| MBPP+ (189) | `gemma3:1b` | 48% | 50% | **62%** | +15 (+10 to +21) |
| MBPP+ (189) | `llama3.2:1b` | 41% | 49% | **62%** | +21 (+15 to +27) |
| MBPP+ (189) | `qwen2.5-coder:1.5b` | 56% | 66% | **70%** | +14 (+9 to +20) |
| MBPP+ (189) | `qwen2.5-coder:3b` | 59% | 66% | **76%** | +16 (+11 to +22) |
| MBPP+ (189) | `llama3.2:3b` | 55% | 58% | **71%** | +16 (+11 to +21) |
| MBPP+ (189) | `qwen3.5:9b` | 63% | not measured | not measured |  |
| HumanEval (164) | `gemma3:1b` | 35% | 39% | **46%** | +10 (+6 to +15) |
| HumanEval (164) | `llama3.2:1b` | 35% | 46% | **52%** | +17 (+11 to +24) |
| HumanEval (164) | `qwen2.5-coder:1.5b` | 71% | 76% | **86%** | +15 (+10 to +21) |
| HumanEval (164) | `qwen2.5-coder:3b` | 83% | 87% | **90%** | +7 (+2 to +12) |
| HumanEval (164) | `llama3.2:3b` | 59% | 65% | **80%** | +22 (+15 to +29) |
| HumanEval (164) | `qwen3.5:9b` | 88% | not measured | not measured |  |
| HumanEval+ (164) | `gemma3:1b` | 32% | 35% | **42%** | +10 (+5 to +15) |
| HumanEval+ (164) | `llama3.2:1b` | 31% | 40% | **46%** | +15 (+9 to +21) |
| HumanEval+ (164) | `qwen2.5-coder:1.5b` | 68% | 73% | **79%** | +12 (+6 to +18) |
| HumanEval+ (164) | `qwen2.5-coder:3b` | 78% | 82% | **84%** | +6 (+1 to +12) |
| HumanEval+ (164) | `llama3.2:3b` | 55% | 60% | **73%** | +18 (+10 to +25) |
| HumanEval+ (164) | `qwen3.5:9b` | 84% | not measured | not measured |  |
| Our exam (20) | `qwen2.5-coder:3b` | 32% | 34% | **39%** | +6 (-2 to +16) |
| Our exam (20) | `qwen3.5:9b` | 44% | 58% | **65%** with errors shown, no vote | +21 (+8 to +35) |
<!-- /DETAILS -->

## Design

Every task is attempted under five conditions:

| Condition | The model gets |
|---|---|
| `baseline` | The task alone |
| `knowledge` | + the cards its adapter chooses, or none if nothing fits |
| `retry` | `knowledge` + up to 3 fresh tries when the visible examples fail, without seeing why |
| `full` | `knowledge` + up to 3 repairs, each time seeing the error |
| `vote` | `knowledge` + 4 to 12 answers, all run and compared, the most agreed-on answer kept. With `--tries 48`, up to 48 while none passes the examples |

`retry` exists because `full` would otherwise look good just for having more tries. The two continue from the same first answer, so the only difference between them is seeing the error. `retry` is what `helloworld serve --check` does by default.

`vote` is what `helloworld serve --check --vote` does. It works like this:

1. The model writes four answers: one as usual, and three with more randomness, some of them after reasoning in words first.
2. All of them run on the examples in the question. Answers that pass fewer examples than the best one are out.
3. The rest run on up to 90 other inputs: calls the model proposes, small changes to the examples, and new mixtures of values seen in the question. Each answer is scored by how many answers return the same thing.
4. If the answers already behave the same, it stops. Otherwise the model writes eight more, and the vote is repeated. If no answer passed the examples, half of the new ones are repairs that see the error.
5. With `--tries 48`, it keeps going while no answer passes the examples, up to 48. Questions that already have a passing answer stop at 12.

The idea is published research, not ours: [MBR-Exec](https://arxiv.org/abs/2204.11454) and [CodeT](https://arxiv.org/abs/2207.10397). The hope is that wrong programs are wrong in different ways, so the shared behaviour is right. It fails when most answers share the same mistake. The vote never sees the hidden tests. [Does the vote itself help?](#does-the-vote-itself-help) shows how much of the gain it explains.

A task counts as **solved** only if every hidden test passes. **Hidden tests passed** gives partial credit, which shows progress on tasks that are too hard to solve completely. The model never sees the hidden tests, and neither does the repair loop.

Intervals are 95% bootstrap intervals that resample whole tasks, because repeats of one task are not independent. Bold means the interval excludes zero. With several comparisons per table, expect an occasional bold result by chance.

## Does the vote itself help?

Not measurably, on MBPP+. Most of the gain comes from writing several answers and dropping those that fail the examples.

Voting writes more answers than a simple retry, so we checked what the vote adds. We graded every answer voting wrote for the 189 exam problems of MBPP+, with at most 12 answers for each. Then we compared the answer it picked with a random one among those that pass the most examples. Both choose from the same answers.

| Model | Random answer | Random, passes the examples | Vote | Best possible | Vote minus random pass |
|---|---|---|---|---|---|
| `gemma3:1b` | 42.4% | 57.9% | 59.8% | 62.4% | +1.9 (-0.2 to +3.9) |
| `llama3.2:1b` | 34.7% | 58.3% | 56.6% | 64.0% | -1.7 (-3.9 to +0.4) |
| `qwen2.5-coder:1.5b` | 47.8% | 68.1% | 68.8% | 74.6% | +0.7 (-1.1 to +2.4) |
| `llama3.2:3b` | 48.1% | 67.9% | 69.8% | 73.0% | +2.0 (-0.0 to +3.9) |
| `qwen2.5-coder:3b` | 52.6% | 68.9% | 68.3% | 76.7% | -0.6 (-2.8 to +1.5) |

- No difference between the vote and a random pass is larger than chance could explain.
- The answers that passed the examples were a mix of right and wrong on only 19 to 31 of the 189 problems, so the vote had little to decide.
- Stopping at the first answer that passes would have solved about as many problems (one more to five fewer for each model) with 2.6 to 4.5 answers instead of 8.1 to 9.8. We worked this out afterwards from the same answers and have not run it on its own.
- This covers questions that contain tests. With few examples or none, the vote may matter more. We have not measured that.

The comparison and its test were fixed in [selection.py](../benchmarks/selection.py) before the first run. A trial on 10 problems came before it and changed nothing. Every answer is in [benchmarks/results/selection/](../benchmarks/results/selection).

## Add a new model to the comparison

When a new open model comes out, two runs put it in the table. The rules are the same for every model:

- MBPP with its tests in the question, the 189 exam problems. This gives the MBPP and MBPP+ rows.
- All 164 HumanEval problems, graded by OpenAI's tests and by EvalPlus's extra inputs. This gives the HumanEval and HumanEval+ rows.
- One answer alone at temperature 0.2, up to three simple new tries, and voting with up to 48 answers. No cards.

```bash
uv run helloworld bench run --model NEW_MODEL --tasks MbppPlus.jsonl.gz --show-tests --half exam --adapter adapters/voting-only.json --repeats 1 -j 4 --tries 48 --conditions baseline retry vote --out benchmarks/results/NEW_MODEL-mbpp.jsonl
```

```bash
uv run helloworld bench run --model NEW_MODEL --tasks HumanEvalPlus.jsonl.gz --adapter adapters/voting-only.json --repeats 1 -j 4 --tries 48 --conditions baseline retry vote --out benchmarks/results/NEW_MODEL-humanevalplus.jsonl
```

Then update the tables here, in the README and on the website. Unfinished runs are left out automatically.

```bash
uv run python benchmarks/readme.py && uv run python site/images.py && uv run python site/build.py
```

**Why the table has no scores for Claude, GPT or Gemini.** Their makers publish scores measured with other prompts, settings and test versions. Next to ours they would look comparable and would not be. Anyone with access can run them with the commands above, through a server that speaks the OpenAI format, and send the result.

## Three sets of tasks

**Our exam.** 40 original Python tasks: 20 `general` ones and 20 `api` ones that need features added in Python 3.11 to 3.14. They are split in half. `helloworld tune` may only use the 20 practice tasks. Scores come from the other 20, the exam, which tuning never sees.

**HumanEval.** The 164 problems [published by OpenAI](https://github.com/openai/human-eval), a public benchmark that others also report. The visible examples are the ones in each problem's own description, where they can be read automatically (140 of 164). The problem's official tests decide the score. We ran the official answers through the sandbox first: 163 of 164 pass everything. The exception is HumanEval/47, whose description contains a known wrong example. We kept it.

**HumanEval+** is the same 164 problems with many more test inputs by EvalPlus. One run gives both scores: `given` in the result file is OpenAI's original test, `passed` is that and the extra inputs. All 164 official solutions pass our grader. For HumanEval/32, which asks for the root of a polynomial, we accept any answer as exact as the official one.

**MBPP, with its tests in the question.** [MBPP](https://github.com/google-research/google-research/tree/master/mbpp) is a benchmark by Google of short problems, each with a few tests, usually three. We use the 378 problems in [EvalPlus](https://github.com/evalplus/evalplus)'s MBPP+ and ask them the way the MBPP paper does: the tests are part of the question, for every condition. That is also how it goes in a project with tests. Each answer gets two marks:

- **Passes the given tests.** The paper's own measure. HelloWorld can run these tests while it works, because the user supplied them. The model alone sees them too, but cannot run them.
- **Passes strict hidden tests.** EvalPlus checks the same answer on many more inputs, which nothing sees before grading. This catches answers that only fit the given tests, so it is always the lower number.

The official solutions pass the given tests in 376 of 378 problems and the hidden ones in 376 of 378. We kept all of them. Two time or memory limits in our sandbox are stricter than EvalPlus's, and count against every condition alike.

We developed the settings for very small models on up to 26 of the 189 practice problems, then froze the settings and ran each model on the other 189 (`--half exam`). The published numbers come only from those.

The first exam attempt crashed partway: comparing 48 answers could produce more output than the sandbox allows. We had seen scores for 15 Gemma questions and 14 Llama questions by then. We made that output smaller (long results are now compared by a fingerprint), changed no setting, deleted the partial files and started every model from zero.

Before grading a public benchmark, every answer is cleaned the same way for every condition: tests, prints and stray text around the function are removed, as EvalPlus does. Our first practice run did not do this. It scored a 0.5B model at 0%, because the model put the word `python` on the first line of its code. We threw that run away: the gap it showed was not real.

Our HumanEval scores are not directly comparable with a leaderboard: we use a chat prompt, a compressed (quantized) model, temperature 0.2 and one answer per problem. Compare the conditions with each other.

The runs on our own exam used an earlier version of voting, with up to 40 inputs instead of 90 and at most 12 answers. We have not repeated them. An earlier HumanEval run of `qwen2.5-coder:3b` with that version solved 151 of 164; the current one, with up to 48 answers, solved 147. The gap could be luck, and we report the newer one because every model ran with it.

`qwen3.5:9b` is there for comparison: one answer, with its thinking turned off, as for all models. Its answer reached our limit of 1,024 tokens on 9 of 189 MBPP problems and 5 of 164 HumanEval problems. If all of those had been right, it would have scored 68% on MBPP+ and 87% on HumanEval+.

## Limits

- **The given-tests score favours HelloWorld by design.** It runs those tests before it answers, so it cannot lose a problem the model's first answer already passed. That is the point of the tool, but the strict hidden score is the fairer sign of whether the code is right.
- **One run per model and problem.** The intervals cover the choice of problems, not how much a model changes from run to run.

- **Voting picks among answers; it cannot create a right one.** On our exam the 3B model solved 1 of 20 tasks alone and 1 of 20 with voting, at 16 times the tokens. If a model never gets a kind of task right, use a stronger model.
- **Voting is for Python functions.** It needs a function name and at least one example or proposed call to compare answers.
- **20 exam tasks is a small sample.** Differences under roughly 10 points are usually not reliable.
- **The same author wrote the cards and our tasks.** Many `api` tasks have a matching card, so this measures the benefit when the right knowledge exists. An automatic check stops cards from containing answers.
- **HumanEval is old and famous.** Models have probably seen its problems in training, which raises every score.
- **Python only.** The cards for other languages are tested for correctness, not for how much they help.

## What we changed along the way

- A first pilot with 12 tasks was discarded. The task wording led models to write endless tests of their own, and there was no partial credit.
- A development run of an earlier design was stopped after 42 task runs and discarded. It had a fifth condition, general coding rules in the system prompt, which was dropped because it showed no effect. That run included tasks that are now in the exam, so we had seen some exam results before the final design.
- The rule that decides whether a card fits was adjusted once, after looking at which cards were picked, not at scores.

- **The first full run solved fewer HumanEval problems with HelloWorld than without, so we changed the product.** Tuning had picked a looser rule for adding cards because it scored a few points higher on 20 practice tasks. On HumanEval that put cards in front of 110 of 164 problems, and `qwen2.5-coder:3b` solved 130 instead of 136. Tuning now starts from no cards and adds them only when the practice gain is clearly larger than chance. We then ran everything again from scratch. The rule changed after we had seen both benchmarks, so treat the second run as a check of the fix, not as fresh evidence. The first run is kept in [benchmarks/results/earlier/](../benchmarks/results/earlier).
- **Fresh tries became the default after these results.** We expected that showing the error would help. For `qwen2.5-coder:3b` it did not: in both runs of both benchmarks, fresh tries scored a little higher, though no single gap is larger than chance could explain. `retry` was in the design from the start as a control, but choosing it afterwards makes its result look slightly better than a new test would. `qwen3.5:9b`, which we ran after this decision, leaned the other way: 65% of hidden tests with errors shown and 58% without, a gap that could also be luck. For a stronger model, try `"show_errors": true`.
- **Voting was developed on the practice half of HumanEval.** `--half practice` gives 82 of the 164 problems. We chose the number of answers, the prompts and the stopping rule on up to 41 of them, then ran all 164 with the final version. On the 82 problems we did not use for choosing, all five models still gained: on HumanEval+, `gemma3:1b` went from 27 to 34 solved, `llama3.2:1b` from 28 to 39, `qwen2.5-coder:1.5b` from 55 to 66, `llama3.2:3b` from 50 to 64, and `qwen2.5-coder:3b` from 69 to 75. The README reports all 164 together, so its gains are partly from problems we tuned on. Earlier versions had also run on every problem, so "not used for choosing" does not mean never seen.
- **The first attempt at that run crashed after a few problems.** Parallel requests shared one search index unsafely. We fixed that, deleted the partial file and started again. No setting changed.
- **The reader that finds examples in a question got better at the same time,** from 106 to 140 readable problems, so `retry` and `full` also moved. Results from before voting are in [benchmarks/results/earlier/](../benchmarks/results/earlier).
- `qwen3.5:9b` ran the exam once per task with the default settings, without tuning. On the public benchmarks it ran alone only. It has not been measured with voting, which would take hours on our laptop.

## Run it

You need Docker and a model in [Ollama](https://ollama.com):

```bash
uv run helloworld tune --model qwen2.5-coder:3b
```

```bash
uv run helloworld bench run --model qwen2.5-coder:3b --half exam --adapter adapters/qwen2.5-coder-3b.json --repeats 1 -j 4
```

For MBPP, download [MbppPlus.jsonl.gz](https://github.com/evalplus/mbppplus_release/releases/tag/v0.2.0) and run:

```bash
uv run helloworld bench run --model gemma3:1b --tasks MbppPlus.jsonl.gz --show-tests --half exam --adapter adapters/voting-only.json --repeats 1 -j 4 --tries 48 --conditions baseline retry vote
```

For HumanEval, download [HumanEval.jsonl.gz](https://github.com/openai/human-eval/blob/master/data/HumanEval.jsonl.gz) and pass it with `--tasks HumanEval.jsonl.gz` instead of `--half exam`.

Results are saved after every task to `benchmarks/results/`. Run the same command again to resume. For another server, such as llama.cpp or vLLM:

```bash
uv run helloworld bench run --model my-model --url http://localhost:8080/v1
```

If your server accepts parallel requests, add `-j 4` to go faster. Recorded seconds are then not comparable, so the report leaves them out.

Print a report from saved results:

```bash
uv run helloworld bench report benchmarks/results/qwen2.5-coder-3b.jsonl
```

Each results file records the model digest, settings, sandbox image, and fingerprints of the tasks and cards, followed by the final answer to every problem. The other answers that voting compared are kept only for the runs in `selection/`. Runs with different fingerprints are not comparable. Exact token-for-token repeats are not guaranteed across hardware or with parallel requests.

## Share your results

Open a pull request with the complete `.jsonl` file, every task included. Do not remove failures or pick the best of several runs.
