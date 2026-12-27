# Contribute benchmarks

[All the ways to contribute](../../CONTRIBUTING.md)

The [roadmap](https://github.com/trishan9/HelloWorld/issues/365) shows what is needed most. Open issues for this part: [benchmark](https://github.com/trishan9/HelloWorld/issues?q=is%3Aissue+is%3Aopen+label%3Abenchmark).

Benchmarks tell us whether HelloWorld really helps. You can add a model, measure a change, or write a new task. [The benchmark page](../benchmark.md) explains the method and its limits.

| Where | What it is |
|---|---|
| [benchmarks/results/](../../benchmarks/results) | One file per run, with every answer |
| [benchmarks/tasks/](../../benchmarks/tasks) | 40 original tasks: our own exam |
| [bench.py](../../src/helloworld/bench.py) | Runs the tests and works out the intervals |
| [public.py](../../src/helloworld/public.py) | Reads HumanEval, MBPP and their stricter versions |
| [benchmarks/readme.py](../../benchmarks/readme.py) | Writes the results table in the README |

## Share benchmark results

You need Docker, a model in Ollama or another local server, and time: it can run overnight. The two commands are in [Add a new model to the comparison](../benchmark.md#add-a-new-model-to-the-comparison). If a run stops, start it again with the same command and it continues.

Commit the whole `.jsonl` file, **whatever the outcome**. A model that HelloWorld does not help is just as useful to know about.

## Measure a change

Changed the voting, the search, a prompt or our model? Run the same command twice, with only `--out` different: once on `main`, and once on your branch. While you are still choosing, use `--half practice`. When you are done, run `--half exam` once and report that.

```bash
uv run helloworld bench compare before.jsonl after.jsonl
```

It shows the change for each condition with a 95% interval, on the tasks both runs finished. If the interval includes zero, it says the change could be luck. Report that as it is; that is a fine result too.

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

`helloworld tune --model <your model>` learns which cards help one model. Run it, then run the exam as in [Tune it to your model](../integrations.md#tune-it-to-your-model). Commit both the file in [adapters/](../../adapters) and the exam results, even if the adapter learned to add no cards.

## Rules that matter here

- Never fill in a number that was not measured.
- Next to an easy score, always show the strict one.
- Never tune on problems you then report.
