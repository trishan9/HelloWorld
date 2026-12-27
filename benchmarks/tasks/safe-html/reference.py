from html import escape
from string.templatelib import Template


def render(value):
    if isinstance(value, Template):
        return html(value)
    if isinstance(value, (list, tuple)):
        return "".join(map(render, value))
    return escape(str(value))


def html(template):
    if not isinstance(template, Template):
        raise TypeError("expected a template string")
    return "".join(p if isinstance(p, str) else render(p.value) for p in template)
