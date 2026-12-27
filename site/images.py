"""Draw the pictures in README.md: python site/images.py

The chart reads the raw result files and the demo is a recorded run, so neither can drift from
the facts. Run it again after new benchmark results. Every picture is complete without its
animation, because some pages pause or remove it.
"""

import base64
import json
import re
import sys
from html import escape
from pathlib import Path
from urllib.parse import unquote

HERE = Path(__file__).parent
OUT = HERE.parent / "docs" / "images"
sys.path.insert(0, str(HERE.parent / "benchmarks"))
import readme  # noqa: E402

FONT = base64.b64encode((HERE / "fonts" / "jetbrains-mono.woff2").read_bytes()).decode()
STYLE = f"""@font-face{{font-family:J;src:url(data:font/woff2;base64,{FONT})}}
text{{font:16px J,ui-monospace,Menlo,Consolas,monospace;fill:#ecfff4;white-space:pre}}
.dim{{fill:#a9cdbb}}.mint{{fill:#3df08a}}.bad{{fill:#ff8674}}.small{{font-size:14px}}
.big{{font-size:21px}}.end{{text-anchor:end}}.mid{{text-anchor:middle}}"""
# "robot" is ours, the rest are the website's.
ROBOT = (
    '<path d="M5 9h14v10H5zM12 9V5M9.500 13.500v1.500M14.500 13.500v1.500M2.500 13v3M21.500 13v3"/>'
)
ICONS = "check plug branch files play people chart leaf search".split()


def svg(height: int, label: str, body: str, css: str = "") -> str:
    """One dark panel, so the picture looks the same on a light and a dark page."""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 {height}" role="img" '
        f'aria-label="{escape(label)}"><style>{STYLE}{css}'
        "@media(prefers-reduced-motion:reduce){*{animation:none!important}}</style>"
        '<defs><linearGradient id="g"><stop stop-color="#3df08a"/>'
        '<stop offset="1" stop-color="#c8ff5c"/></linearGradient>'
        '<radialGradient id="glow" cx=".85" cy="0" r="1"><stop stop-color="#14553a"/>'
        '<stop offset="1" stop-color="#082016"/></radialGradient></defs>'
        f'<rect x=".5" y=".5" width="839" height="{height - 1}" rx="16" fill="url(#glow)" '
        f'stroke="#1d4d39"/>{body}</svg>\n'
    )


def banner() -> str:
    # "HelloWorld" in our heading font, as an outline, because pages do not load fonts for pictures.
    title = (HERE / "title.txt").read_text(encoding="utf-8").strip()
    lines, ends = [], [70, 113, 157, 200]
    for i, y in enumerate(ends):
        good = i != 1
        color = "#3df08a" if good else "#ff8674"
        lines.append(
            f'<path class="wire" d="M560 135C600 135 600 {y} 640 {y}" stroke="{color}"/>'
            f'<rect x="640" y="{y - 11}" width="62" height="22" rx="6" fill="#0b2a1d" '
            f'stroke="{color}"/><path d="M650 {y}h{(28, 40, 34, 24)[i]}" stroke="{color}" '
            'stroke-width="3" stroke-linecap="round"/>'
        )
        if good:
            lines.append(
                f'<path class="wire" d="M702 {y}C738 {y} 730 135 762 135" stroke="#3df08a"/>'
            )
        else:
            lines.append(
                f'<path d="m712 {y - 5} 10 10m0-10-10 10" stroke="#ff8674" stroke-width="2.500"/>'
            )
    return svg(
        270,
        "HelloWorld: make small AI models better at code",
        f'<path transform="translate(44 134)" fill="url(#g)" d="{title}"/>'
        '<text x="46" y="180" class="big">Make small AI models</text>'
        '<text x="46" y="210" class="big">better at code.</text>'
        f'<g fill="none" stroke-width="2">{"".join(lines)}</g>'
        '<circle cx="552" cy="135" r="9" fill="#c8ff5c"/>'
        '<g class="win"><circle cx="782" cy="135" r="21" fill="#3df08a"/><path d="m772.500 '
        '135.500 6.500 6.500 13-13.500" fill="none" stroke="#05140d" stroke-width="4" '
        'stroke-linecap="round" stroke-linejoin="round"/></g>',
        ".wire{stroke-dasharray:5 5;animation:run 1.200s linear infinite}"
        "@keyframes run{to{stroke-dashoffset:-20}}"
        ".win{transform-box:fill-box;transform-origin:center;animation:beat 2.400s ease-in-out "
        "infinite}@keyframes beat{50%{transform:scale(1.080)}}",
    )


def vote() -> str:
    """The recorded run from the website: several answers, what each returned, and the choice."""
    d = json.loads((HERE / "demo.json").read_text(encoding="utf-8"))
    n = len(d["answers"])
    same = sum(a["same"] for a in d["answers"])
    out = [
        '<circle cx="28" cy="26" r="6" fill="#ff8674"/><circle cx="48" cy="26" r="6" '
        'fill="#ffcb5e"/><circle cx="68" cy="26" r="6" fill="#3df08a"/>',
        f'<text x="420" y="31" class="dim small mid">{d["model"]} + HelloWorld</text>',
        '<path d="M1 50h838" stroke="#1d4d39"/>',
        '<text x="28" y="86"><tspan class="mint">&gt; </tspan>How many rooms do these meetings '
        "need?</text>",
        f'<text x="28" y="114" class="dim">  {escape(d["probe"])}</text>',
    ]
    for i, a in enumerate(d["answers"]):
        y, tone = 152 + i * 36, "mint" if a["same"] else "bad"
        mark = "✓" if a["same"] else "✗"
        note = "  picked" if i == d["pick"] else ""
        out.append(
            f"<g>"
            f'<rect x="28" y="{y - 23}" width="784" height="32" rx="7" fill="#0b2a1d"'
            + (' class="picked" stroke="#3df08a" stroke-width="1.500"' if note else "")
            + f'/><text x="44" y="{y - 2}">answer {i + 1}</text>'
            f'<text x="180" y="{y - 2}" class="dim">{len(a["code"].strip().splitlines())} lines, '
            f'ran in the sandbox</text><text x="530" y="{y - 2}">returned {escape(a["returns"])}'
            f'</text><text x="796" y="{y - 2}" class="{tone} end">{mark}{note}</text></g>'
        )
    y = 152 + n * 36 + 12
    out.append(
        f'<g><text x="28" y="{y}">'
        f'<tspan class="mint">{same} of {n} agree.</tspan> The first answer alone was wrong.'
        "</text></g>"
    )
    return svg(
        y + 26,
        f"A recorded run: {same} of {n} answers agree on 2 rooms, and the first answer, 4, is "
        "rejected",
        "".join(out),
        ".picked{animation:glow 2.400s ease-in-out infinite}"
        "@keyframes glow{50%{stroke:#c8ff5c;fill:#14553a}}",
    )


def results() -> str:
    """The strict scores only: they are the harder proof."""
    rows = readme.scores()
    out, y = [], 40
    out.append(
        f'<text x="28" y="{y}">Problems solved, strict hidden tests</text>'
        f'<rect x="478" y="{y - 12}" width="14" height="14" rx="3" fill="#4b7f69"/>'
        f'<text x="500" y="{y}" class="dim small">model alone</text>'
        f'<rect x="628" y="{y - 12}" width="14" height="14" rx="3" fill="url(#g)"/>'
        f'<text x="650" y="{y}" class="dim small">with HelloWorld</text>'
    )
    for group in ("hidden", "humanevalplus"):
        y += 48
        out.append(f'<text x="28" y="{y}" class="big">{readme.NAMES[group][0]}</text>')
        y += 14
        for r in (r for r in rows if r["group"] == group):
            y += 32
            a, b = r["before"], r["after"]
            wide = 440  # pixels for 100%
            out.append(f'<text x="28" y="{y}" class="small">{escape(r["model"])}</text>')
            out.append(
                f'<rect x="230" y="{y - 14}" width="{wide}" height="18" rx="5" fill="#0b2a1d"/>'
            )
            if b is not None:
                out.append(
                    f'<rect x="230" y="{y - 14}" width="{wide * b:.0f}" height="18" '
                    'rx="5" fill="url(#g)"/>'
                )
            out.append(
                f'<rect x="230" y="{y - 14}" width="{wide * a:.0f}" height="18" rx="5" '
                'fill="#4b7f69"/>'
            )
            says = (
                f'{a:.0%} → <tspan class="mint">{b:.0%}</tspan>'
                if b is not None
                else f"{a:.0%} alone"
            )
            out.append(f'<text x="812" y="{y}" class="end">{says}</text>')
    return svg(
        y + 30,
        "Strict scores of each model alone and with HelloWorld. The table below has the numbers.",
        "".join(out),
    )


def main() -> None:
    (OUT / "icons").mkdir(parents=True, exist_ok=True)
    sprite = (HERE / "sprite.svg").read_text(encoding="utf-8")
    icons = {n: re.search(rf'id="i-{n}"[^>]*>(.*?)</symbol>', sprite, re.S)[1] for n in ICONS}
    for name, shape in {**icons, "robot": ROBOT}.items():
        (OUT / "icons" / f"{name}.svg").write_text(
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24" '
            'fill="none" stroke="#16a35f" stroke-width="2" stroke-linecap="round" '
            f'stroke-linejoin="round">{shape}</svg>\n',
            encoding="utf-8",
        )
    head = (HERE / "head.html").read_text(encoding="utf-8")
    logo = unquote(re.search(r'href="data:image/svg\+xml,([^"]+)"', head)[1]).replace("'", '"')
    (OUT / "logo.svg").write_text(logo + "\n", encoding="utf-8")
    for draw in (banner, vote, results):
        (OUT / f"{draw.__name__}.svg").write_text(draw(), encoding="utf-8")


if __name__ == "__main__":
    main()
