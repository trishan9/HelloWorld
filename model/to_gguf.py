"""Write merged Qwen2 weights as a GGUF file, which Ollama, LM Studio and llama.cpp all read.

Settings and vocabulary are copied from a GGUF file of the same base model.
python to_gguf.py MERGED_FOLDER BASE.gguf OUT.gguf
"""

import re
import sys

import mlx.core as mx

NAMES = {
    "input_layernorm": "attn_norm", "post_attention_layernorm": "ffn_norm",
    "self_attn.q_proj": "attn_q", "self_attn.k_proj": "attn_k", "self_attn.v_proj": "attn_v",
    "self_attn.o_proj": "attn_output", "mlp.gate_proj": "ffn_gate", "mlp.up_proj": "ffn_up",
    "mlp.down_proj": "ffn_down",
}  # fmt: skip
OUTER = {"model.embed_tokens": "token_embd", "model.norm": "output_norm", "lm_head": "output"}


def rename(name: str) -> str:
    stem, kind = name.rsplit(".", 1)
    layer = re.fullmatch(r"model\.layers\.(\d+)\.(.+)", stem)
    return f"blk.{layer[1]}.{NAMES[layer[2]]}.{kind}" if layer else f"{OUTER[stem]}.{kind}"


if __name__ == "__main__":
    merged, base, out = sys.argv[1:]
    known, settings = mx.load(base, format="gguf", return_metadata=True)
    settings = {k: v for k, v in settings.items() if v is not None}
    settings["general.file_type"] = mx.array(1, mx.uint32)  # mostly 16-bit
    settings.pop("general.quantization_version", None)
    weights = {}
    for name, value in mx.load(f"{merged}/model.safetensors").items():
        small = value.ndim == 1  # norms and biases stay in full precision
        weights[rename(name)] = value.astype(mx.float32 if small else mx.float16)
    missing = set(known) - set(weights)
    if missing - {"output.weight"}:
        raise SystemExit(f"Not in the merged model: {sorted(missing)[:5]}")
    mx.save_gguf(out, weights, settings)
    print(f"{len(weights)} tensors written to {out}")
