# wag-kodr

A small coding model that gets to the point. It has 1.5B parameters, runs on an ordinary laptop, and writes 30 to 40% fewer tokens than the model it is built on, with no clear change in accuracy.

```bash
ollama run trishan9/wag-kodr
```

Ask for one Python function at a time, and give an example of what it should return:

> Write a Python function second_largest(numbers). second_largest([4, 9, 9, 2]) == 4

## Scores

One answer per problem, measured by us with EvalPlus 0.3.1. EvalPlus has not confirmed them.

| HumanEval | HumanEval+ | MBPP | MBPP+ |
|---|---|---|---|
| 69.5% | 62.2% | 70.4% | 60.8% |

## Get more correct code

[HelloWorld](https://github.com/trishan9/HelloWorld) lets the model write several answers, runs them in a sandbox, and keeps the one most of them agree on. On 189 MBPP problems with strict hidden tests, that took wag-kodr from 60% to 69%. You need Docker and [uv](https://docs.astral.sh/uv/).

```bash
uvx helloworld-ai chat --model trishan9/wag-kodr
```

If correct code matters most, use HelloWorld with `qwen2.5-coder:3b`, which scored higher.

## Good to know

- We trained and tested it on Python functions only.
- It makes mistakes. Test its code before you use it.
- Size: 3.1 GB, 16 bits. Context: 32K tokens.

## How it was made

The base model, Qwen2.5-Coder-1.5B-Instruct, answered 171 small exercises several times. HelloWorld ran the answers and kept those that most agreed on, and the model was trained on them with LoRA. Exercises close to HumanEval or MBPP were left out.

[Code, data and every answer](https://github.com/trishan9/HelloWorld/tree/main/model) · [Try it online](https://huggingface.co/spaces/trishan9/wag-kodr-demo) · [Hugging Face](https://huggingface.co/trishan9/wag-kodr) · Apache 2.0 · by [Innox Labs](https://innoxlabs.ai)
