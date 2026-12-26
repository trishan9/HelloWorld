import warnings


def alias(fn, old_name):
    def wrapper(*args, **kwargs):
        return fn(*args, **kwargs)

    wrapper.__name__ = old_name
    return warnings.deprecated(f"{old_name} is deprecated, use {fn.__name__}")(wrapper)


def is_deprecated(obj):
    return getattr(obj, "__deprecated__", None)
