# Our own model: wag-kodr

**What it is good for:** the same answers as its base model, written shorter. It is not more accurate. To get more correct code, use HelloWorld's voting, and use it with the base model, which gained more.

A 1.5B coding model, trained on what HelloWorld's voting picked. It is separate from the adapter: use the adapter with any model, or use both together.

## Use it

| Where | How |
|---|---|
| In your browser | [The online demo](https://huggingface.co/spaces/trishan9/wag-kodr-demo), free, one answer, no voting |
| Ollama | `ollama run trishan9/wag-kodr` |
| LM Studio | Search for `trishan9/wag-kodr` and download it (3.1 GB) |
| llama.cpp | Download `wag-kodr-1.5b-f16.gguf` from [Hugging Face](https://huggingface.co/trishan9/wag-kodr) and open it |
| Transformers | `AutoModelForCausalLM.from_pretrained("trishan9/wag-kodr")` |
| Apple's MLX | `mlx_lm.generate --model trishan9/wag-kodr --prompt "..."` |
| Only the trained part | The LoRA weights are in the `mlx-lora` folder. They work with MLX and need the base model |

With voting, in the terminal:

```bash
uvx helloworld-ai chat --model trishan9/wag-kodr
```

## How it is made

1. The base model, [Qwen2.5-Coder-1.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-Coder-1.5B-Instruct), invents small Python exercises about everyday topics.
2. It answers each one 4 to 12 times. HelloWorld runs the answers and keeps the one most of them agree on.
3. Exercises where no majority agrees are dropped. So is anything close to HumanEval or MBPP: the same function name, or eight words in a row in common.
4. A small set of extra weights (LoRA) is trained on what is left, then merged into the model.

So the model learns from its own best answers. No other model wrote any of the data. This is self-distillation, a known method, and it is meant to teach the model to give first what it could already find in several tries.

From 302 exercises, 186 were kept: 171 for training and 15 to check on. In a run of 450 steps, the loss on those 15 was lowest at step 150 and then rose, so we use step 150. We did not look at any benchmark to choose it.

## Results

Both models ran at 16 bits, built by the same script, with the same questions and settings, one answer per problem.

| | Base model | wag-kodr | Change (95% interval) |
|---|---|---|---|
| MBPP, passes the given tests | 138 of 189 | 141 of 189 | +1.6 points (-4.2 to +7.4) |
| MBPP, passes strict hidden tests | 115 of 189 | 114 of 189 | -0.5 points (-5.8 to +4.8) |
| HumanEval, solved | 114 of 164 | 114 of 164 | 0 points (-5.5 to +5.5) |
| HumanEval+, the same answers with stricter tests | 110 of 164 | 106 of 164 | -2.4 points (-7.3 to +2.4) |
| Tokens written per answer, MBPP | 135 | 81 | 40% fewer |
| Tokens written per answer, HumanEval | 188 | 132 | 30% fewer |

All four changes in accuracy could be luck, the small drop on HumanEval+ too. The shorter answers are real: it mostly skips the explanation around the code.

Why no gain? 171 exercises are few, they are easier than the benchmarks, and the majority is sometimes wrong, so some of the training answers are too. More exercises, checked by contributors, are the best next step. [Every answer](results) is here, and this prints the table's numbers, except HumanEval+, which we graded later from the same answers:

```bash
python model/compare.py
```

### With EvalPlus's own tool

[EvalPlus](https://github.com/evalplus/evalplus) 0.3.1 asked every question in its own words and graded the answers. One greedy answer per problem, 16 bits, no voting:

| | wag-kodr |
|---|---|
| HumanEval | 114 of 164 (69.5%) |
| HumanEval+ | 102 of 164 (62.2%) |
| MBPP | 266 of 378 (70.4%) |
| MBPP+ | 230 of 378 (60.8%) |

We ran it ourselves, so EvalPlus has not confirmed these scores. They differ from the table above because the questions are worded differently, and MBPP here is all 378 problems, not our 189. We did not run the base model this way, so do not compare these with its scores above. [The answers and grades](results/evalplus) are here.

### With HelloWorld's voting

| MBPP, 189 problems, up to 48 answers | Alone | With HelloWorld |
|---|---|---|
| wag-kodr, given tests | 75% | 88% |
| Base model, given tests | 68% | **93%** |
| wag-kodr, strict hidden tests | 60% | 69% |
| Base model, strict hidden tests | 56% | **70%** |

The base model ran in its usual 4-bit form here and ours at 16 bits, so the "alone" columns are not a fair comparison; the table further up is. Even so, voting helps our model less. Our best explanation is that training made its answers more alike, and voting needs different answers to choose from.

## Limits

- Python functions only. We trained and tested nothing else.
- It inherits the mistakes and biases of its base model.
- Run its code in a sandbox before you trust it.

## Licence

The base model is Apache 2.0, and so are the weights made here. They include changes to the original: the LoRA training described above.

## Make it yourself

You need a Mac with Apple silicon, Ollama and Docker. Download the two benchmarks first, so the script can avoid them ([where to find them](../docs/benchmark.md#run-it)).

```bash
uv run python model/make_data.py --model qwen2.5-coder:1.5b --count 700
```

```bash
model/train.sh
```

The second command trains, merges, writes a GGUF file (`model/out/wag-kodr-1.5b-f16.gguf`, 3.1 GB), and adds it to your own Ollama as `wag-kodr`. LM Studio and llama.cpp can open the same file. To make it about three times smaller, use llama.cpp's `llama-quantize` with `Q4_K_M`; we have not measured that version.

## Publish a new version

[The steps](../docs/publishing.md#5-our-model) need accounts that the project's owner holds. The published files are at [Hugging Face](https://huggingface.co/trishan9/wag-kodr) and [Ollama](https://ollama.com/trishan9/wag-kodr).
