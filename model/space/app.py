"""An online demo of wag-kodr. It only writes code. It never runs any."""

import os
from threading import Thread

import gradio as gr
import spaces
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, TextIteratorStreamer

MODEL = os.environ.get("MODEL", "trishan9/wag-kodr")
REPO = "https://github.com/trishan9/HelloWorld"
MOST_READ = 6000  # tokens of conversation
MOST_WRITTEN = 768

gpu = torch.cuda.is_available()
tokenizer = AutoTokenizer.from_pretrained(MODEL)
model = AutoModelForCausalLM.from_pretrained(
    MODEL, dtype=torch.float16 if gpu else torch.bfloat16
).to("cuda" if gpu else "cpu")


def words(content) -> str:
    """The text of a message, which newer versions of Gradio send as a list of parts."""
    if isinstance(content, str):
        return content
    return "".join(p.get("text", "") for p in content if isinstance(p, dict))


@spaces.GPU(duration=40)
def answer(message: str, history: list[dict]):
    messages = [{"role": m["role"], "content": words(m["content"])} for m in history]
    messages.append({"role": "user", "content": message})
    inputs = tokenizer.apply_chat_template(
        messages, add_generation_prompt=True, return_tensors="pt", return_dict=True
    ).to(model.device)
    if inputs["input_ids"].shape[1] > MOST_READ:
        raise gr.Error("This conversation is too long for the demo. Start a new one.")
    stream = TextIteratorStreamer(
        tokenizer, skip_prompt=True, skip_special_tokens=True, timeout=120
    )
    settings = {**inputs, "streamer": stream, "max_new_tokens": MOST_WRITTEN, "do_sample": False}
    settings |= {"temperature": None, "top_p": None, "top_k": None}
    Thread(target=model.generate, kwargs=settings, daemon=True).start()
    text = ""
    for piece in stream:
        text += piece
        yield text


gr.ChatInterface(
    answer,
    title="wag-kodr",
    description=(
        "A 1.5B coding model that keeps its answers short. Ask for a Python function and give an "
        "example. It makes mistakes, so test the code before you use it. "
        f"[Model](https://huggingface.co/trishan9/wag-kodr) · [HelloWorld]({REPO})"
    ),
    examples=[
        "Write a Python function second_largest(numbers). second_largest([4, 9, 9, 2]) == 4",
        "Write a Python function is_palindrome(text) that ignores spaces and capital letters.",
        "Write a Python function that counts how often each word appears in a text.",
    ],
    cache_examples=False,
    api_name="chat",
).queue(max_size=20).launch()
