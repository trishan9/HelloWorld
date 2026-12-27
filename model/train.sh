#!/bin/sh
# Trains LoRA weights with Apple's MLX, merges them, and loads the result into Ollama.
# Needs `ollama pull qwen2.5-coder:1.5b`, and the base weights from Hugging Face in $BASE.
set -eu
cd "$(dirname "$0")"
BASE=${BASE:-../.cache/qwen-1.5b}
PY=${PY:-../.cache/mlx/bin/python}
[ -x "$PY" ] || { uv venv -p 3.13 ../.cache/mlx && uv pip install -p "$PY" mlx-lm; }
"$PY" -m mlx_lm lora --config lora.yaml --model "$BASE" --train
"$PY" -m mlx_lm fuse --model "$BASE" --adapter-path out/lora --save-path out/merged
BLOB=$(ollama show qwen2.5-coder:1.5b --modelfile | sed -n 's/^FROM //p')
"$PY" to_gguf.py out/merged "$BLOB" out/wag-kodr-1.5b-f16.gguf
ollama create wag-kodr -f Modelfile
