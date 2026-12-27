# Contribute to our model

[All the ways to contribute](../../CONTRIBUTING.md)

The [roadmap](https://github.com/trishan9/HelloWorld/issues/365) shows what is needed most. Open issues for this part: [model](https://github.com/trishan9/HelloWorld/issues?q=is%3Aissue+is%3Aopen+label%3Amodel).

[wag-kodr](../../model) is a 1.5B coding model, trained on answers that HelloWorld's voting picked. Today it writes shorter answers than its base model and is **not** more accurate. The likely reasons are few training exercises (171), easy ones, and some wrong answers among them. You can help with all three, and the first way needs only a text editor.

## How it is made

```mermaid
flowchart LR
    topics["Topics"] --> invent["The base model<br>invents exercises"]
    invent --> solve["It answers each one<br>4 to 12 times"]
    solve --> vote["HelloWorld keeps the answer<br>most of them agree on"]
    vote --> train["Train small extra weights"]
    train --> test["Measure against<br>the base model"]
```

| File | What it is |
|---|---|
| [make_data.py](../../model/make_data.py) | Invents exercises, votes on the answers, drops anything close to a benchmark |
| [data/voted.jsonl](../../model/data/voted.jsonl) | Every exercise, with the reason if it was dropped |
| [data/train.jsonl](../../model/data/train.jsonl), [data/valid.jsonl](../../model/data/valid.jsonl) | What the model trains on and is checked on. Written by `make_data.py` |
| [lora.yaml](../../model/lora.yaml) | Training settings |
| [train.sh](../../model/train.sh) | Trains, merges, and adds the model to your own Ollama |
| [compare.py](../../model/compare.py) | Compares it with the base model, with intervals |

## Check the training answers

No GPU, no Docker, and it helps directly. Print an exercise and its answer; change `[0]` to `[1]`, `[2]` and so on for the next ones:

```bash
uv run python -c "import json; r = [x for x in map(json.loads, open('model/data/voted.jsonl', encoding='utf-8')) if 'answer' in x][0]; print('Number', r['number'], '\n' + r['spec'], '\n\n' + r['answer'])"
```

Does the code do what the description says, also for empty input? Is the description clear enough to have one right answer? If not, find the line with that `number` in `voted.jsonl`, remove its `answer`, and add the reason:

```json
"dropped": "wrong answer: ignores negative numbers"
```

Leave `train.jsonl` and `valid.jsonl` alone; we rebuild them before the next training run. If you would rather not edit the file, open an issue with the number and what is wrong.

## Make more exercises

You need Ollama, Docker, and the benchmark files, which the script reads only to stay away from them ([where to get them](../benchmark.md#run-it)). It continues where the last run stopped, so a higher count adds new exercises:

```bash
uv run python model/make_data.py --model qwen2.5-coder:1.5b --count 900
```

The list of topics is shuffled in a fixed order, and `number` is a place in that order. So if you change `THINGS` or `ACTIONS`, every number changes meaning: write to a new folder with `--out`.

## Train a version

You need a Mac with Apple silicon, and the [base weights](https://huggingface.co/Qwen/Qwen2.5-Coder-1.5B-Instruct) in `.cache/qwen-1.5b`, or anywhere else with `BASE=/path/to/weights`.

```bash
model/train.sh
```

Then measure it against the base model with the same script, at the same precision ([how](benchmarks.md#measure-a-change)), and send the result files with your pull request, even if it got worse. Do not commit weights; they are too big for this repository.

## Bigger ideas

- Harder exercises, and ones with two or more steps
- Stricter voting: keep only exercises where nearly all answers agree
- Training scripts for NVIDIA cards, or for a free notebook
- Languages other than Python, once voting supports them
- The smaller `Q4_K_M` version: does it score the same?

## Rules that matter here

- **Never train on a benchmark.** Nothing from HumanEval, MBPP or our own exam may enter the data, not even reworded.
- **Say where data comes from.** Send only data you may share under the MIT licence. Many commercial AI services do not allow their answers to be used for training other models, so do not send those.
- **Choose settings without looking at the exam.** Use the validation exercises.
