# EvalPlus submission, ready to copy

Open [the request form](https://github.com/evalplus/evalplus/issues/new?template=model_eval_request.yml) once wag-kodr is on Hugging Face, and replace `YOUR_NAME`.

**Title:** 🤗 [REQUEST] - wag-kodr

**Model introduction**

> wag-kodr is a 1.5B Python coding model, fine-tuned from Qwen2.5-Coder-1.5B-Instruct with LoRA on 171 self-made exercises. The base model answered each exercise 4 to 12 times, the answers were run, and the one most of them agreed on was kept. In our tests it writes 30 to 40% fewer tokens than its base model, with no clear change in accuracy (HumanEval 114 and 114 of 164, HumanEval+ 106 against 110). We do not claim higher accuracy.

**Model URL**

> https://huggingface.co/YOUR_NAME/wag-kodr

**Additional information**

> Precision: 16-bit. Weights: 3.1 GB. It uses the chat template of its base model and loads with transformers or vLLM. Please use one greedy answer per problem and no extra tools.
>
> Training data: https://github.com/trishan9/HelloWorld/tree/main/model/data
> Method and every answer from our own tests: https://github.com/trishan9/HelloWorld/tree/main/model
>
> Our own run of evalplus 0.3.1, greedy, 16-bit: HumanEval 69.5, HumanEval+ 62.2, MBPP 70.4, MBPP+ 60.8. Answers and grades: https://github.com/trishan9/HelloWorld/tree/main/model/results/evalplus
> Grading MBPP+ needed about 6 GB of memory here. With a 3 GB limit grading hung.

**Decontamination**

> No HumanEval or MBPP problem was used for training. An exercise was dropped if its function had the same name as one in HumanEval+ or MBPP+, or if its code shared any 8 words in a row with their problems or solutions. The filter is in model/make_data.py. We did not check what the base model was trained on.

**Author:** Yes

**Data:** Yes

**Security** and **Integrity:** read both statements and tick them yourself.
