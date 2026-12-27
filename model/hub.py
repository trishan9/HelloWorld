"""Put everything Hugging Face needs in one folder: python model/hub.py

It uploads nothing. docs/publishing.md has the upload command.
"""

import json
import os
import re
import shutil
from pathlib import Path

HERE = Path(__file__).parent
OUT = HERE / "out" / "hub"
LORA = """# wag-kodr, LoRA weights only

The small set of trained weights (step 150), before merging. They are in Apple's MLX format, so they
work with `mlx-lm`, not with PEFT. They need the base model, `Qwen/Qwen2.5-Coder-1.5B-Instruct`. For
everything else, use the full model in the main folder.
"""
REPO = "https://github.com/trishan9/HelloWorld/blob/main"
CARD = """---
license: apache-2.0
base_model: Qwen/Qwen2.5-Coder-1.5B-Instruct
base_model_relation: finetune
library_name: transformers
pipeline_tag: text-generation
language: [en]
tags: [code, python, lora, self-distillation, gguf]
---

"""


def card() -> str:
    """The model page: our README, with links that also work away from GitHub."""
    text = (HERE / "README.md").read_text(encoding="utf-8")
    text = text.split("## Make it yourself")[0].rstrip()
    text = text.replace("# Our own model: wag-kodr", "# wag-kodr", 1)
    text = text.replace("](../", f"]({REPO}/").replace("](results", f"]({REPO}/model/results")
    left = re.findall(r"\]\((?!https://)[^)]*\)", text)
    assert not left, f"These links would break on Hugging Face: {left}"
    make = f"[How to make it yourself]({REPO}/model/README.md#make-it-yourself)"
    return f"{CARD}{text}\n\n{make}\n"


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    files = [f for f in (HERE / "out" / "merged").iterdir() if f.name != "README.md"]
    for file in [*files, HERE / "out" / "wag-kodr-1.5b-f16.gguf"]:
        if not (OUT / file.name).exists():
            os.link(file, OUT / file.name)  # the same file, so no extra disk space
    shutil.copy(HERE.parent / ".cache" / "qwen-1.5b" / "LICENSE", OUT / "LICENSE")
    (OUT / "README.md").write_text(card(), encoding="utf-8")
    lora = OUT / "mlx-lora"
    lora.mkdir(exist_ok=True)
    trained = HERE / "out" / "lora"
    config = json.loads((trained / "adapter_config.json").read_text(encoding="utf-8"))
    config = {k: config[k] for k in ("fine_tune_type", "num_layers", "lora_parameters")}
    (lora / "adapter_config.json").write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")
    (lora / "README.md").write_text(LORA, encoding="utf-8")
    shutil.copy(trained / "adapters.safetensors", lora)
    for file in sorted(f for f in OUT.rglob("*") if f.is_file()):
        print(f"{file.stat().st_size / 1e6:9.1f} MB  {file.relative_to(OUT)}")


if __name__ == "__main__":
    main()
