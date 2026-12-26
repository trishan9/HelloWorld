import json
from compression import zstd


def pack(data):
    return zstd.compress(json.dumps(data).encode())


def unpack(blob):
    try:
        data = json.loads(zstd.decompress(blob))
    except zstd.ZstdError as exc:
        raise ValueError("not zstd data") from exc
    if not isinstance(data, dict):
        raise ValueError("not an object")
    return data
