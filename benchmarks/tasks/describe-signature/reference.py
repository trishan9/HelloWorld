from annotationlib import Format, ForwardRef, get_annotations


def field_types(cls):
    return get_annotations(cls, format=Format.STRING)


def unresolved(cls):
    found = get_annotations(cls, format=Format.FORWARDREF)
    return sorted(name for name, value in found.items() if isinstance(value, ForwardRef))
