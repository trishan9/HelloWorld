import copy
import tomllib


def merge(base, extra):
    for key, value in extra.items():
        if isinstance(value, dict) and isinstance(base.get(key), dict):
            merge(base[key], value)
        else:
            base[key] = value
    return base


def load(path, defaults):
    result = copy.deepcopy(defaults)
    try:
        with open(path, "rb") as f:
            return merge(result, tomllib.load(f))
    except FileNotFoundError:
        return result
    except tomllib.TOMLDecodeError as exc:
        raise ValueError(f"{path}: {exc}") from exc
