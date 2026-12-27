"""Build the landing page into _site/. Every number and card on it comes from this repository.

uv run python site/build.py
"""

from __future__ import annotations

import datetime
import hashlib
import html
import json
import re
import shutil
import sys
from pathlib import Path
from string import Template

from helloworld.cards import Card, Library

sys.path.insert(0, str(Path(__file__).parent.parent / "benchmarks"))
import readme  # noqa: E402

HERE = Path(__file__).parent
ROOT = HERE.parent
OUT = ROOT / "_site"
LAB = "https://innoxlabs.ai"
PYPI = "https://pypi.org/project/helloworld-ai/"
HUB = "https://huggingface.co/trishan9/wag-kodr"
OLLAMA = "https://ollama.com/trishan9/wag-kodr"
REPO = "https://github.com/trishan9/HelloWorld"
SITE = "https://helloworld.innoxlabs.ai/"
PAGES = {"index": "", "leaderboard": "leaderboard.html"}
esc = html.escape


def wall(people: list[dict]) -> str:
    out = []
    for p in people:
        login = esc(p["login"])
        out.append(
            f'<li><a href="https://github.com/{login}" aria-label="{login} on GitHub">'
            f'<img src="https://avatars.githubusercontent.com/u/{p["id"]}?v=4&amp;s=120" '
            f'alt="{login}" width="120" height="120" decoding="async"></a></li>'
        )
    return "\n".join(out)


def programs(people: list[dict]) -> str:
    rows = [
        {
            "login": p["login"],
            "file": p.get("file", ""),
            "verb": "wrote" if p.get("added") else "worked on",
            "code": p.get("code", ""),
        }
        for p in people
    ]
    return json.dumps(rows, ensure_ascii=False).replace("</", "<\\/")


def prose(text: str) -> str:
    """The small part of Markdown that cards use."""
    out = []
    for block in re.split(r"\n\s*\n", text.strip()):
        block = esc(block, quote=False)
        block = re.sub(r"`([^`\n]+)`", r"<code>\1</code>", block)
        block = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", block)
        if re.match(r"\s*[-*] ", block):
            items = re.split(r"\n?\s*[-*] ", block)[1:]
            out.append("<ul>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>")
        else:
            out.append(f"<p>{block}</p>")
    return "".join(out)


def band(card: Card, guide) -> str:
    text = card.body.split("```", 1)[0]
    note = card.when or text.strip().split("\n")[0]
    note = re.sub(r"[`*]", "", note)
    note = note if len(note) <= 150 else note[:147].rsplit(" ", 1)[0] + "…"
    find = f"{card.title} {note} {guide.name} {card.id}".lower()
    lang = "py" if card.guide in ("algorithms", "machine-learning") else guide.file.split(".")[-1]
    return (
        f'<details data-topic="{card.guide}" data-find="{esc(find)}"><summary>'
        f'<span class="t1">{esc(card.title)}</span><span class="g">{esc(guide.name)}</span>'
        f'<span class="w">{esc(note)}</span></summary><div class="card">{prose(text)}'
        f'<pre tabindex="0" data-lang="{lang}"><code>{esc(card.example.rstrip())}</code></pre>'
        f'<p class="prints">Prints</p><pre tabindex="0"><code>'
        f"{esc((card.expected or '').rstrip())}</code></pre>"
        f'<p>Compare it with the <a href="{esc(card.source)}">official source</a>, or '
        f'<a href="{REPO}/blob/main/knowledge/{card.guide}/{card.path.name}">improve this card'
        "</a> on GitHub.</p>"
        f"</div></details>"
    )


def shelves(library: Library) -> tuple[str, str]:
    first = ["algorithms", "machine-learning", "python"]
    tabs, rows = [], []
    for name in first + [g for g in library.guides if g not in first]:
        guide = library.guides[name]
        cards = [c for c in library.cards.values() if c.guide == name]
        cards.sort(key=lambda c: (c.step or 99, c.title))
        tabs.append(
            f'<button type="button" data-topic="{name}" aria-pressed="false">{esc(guide.name)}'
            f"<span>{len(cards)}</span></button>"
        )
        rows += [band(c, guide) for c in cards]
    return "\n".join(tabs), "\n".join(rows)


GROUPS = {
    "given": "A benchmark by Google: {tasks} short Python problems we never tuned on. Each "
    "question includes its tests. The model alone can read them. HelloWorld also runs them, as "
    "you would in a project with tests.",
    "hidden": 'The same answers, graded with many more inputs by <a href="https://github.com/'
    'evalplus/evalplus">EvalPlus</a>. Nobody sees these tests before grading.',
    "humaneval": '<a href="https://github.com/openai/human-eval">A benchmark by OpenAI</a>: '
    "{tasks} problems with hidden tests. The question often shows an example or two.",
    "humanevalplus": 'The same answers, graded with many more inputs by <a href="https://github.'
    'com/evalplus/evalplus">EvalPlus</a>. Nobody sees these tests before grading.',
    "exam": "{tasks} tasks we wrote and kept apart from the ones used for tuning. The score is "
    "the share of hidden tests passed.",
}


def wins(rows: list[dict]) -> str:
    """The clearest case of a smaller model with HelloWorld passing a bigger one alone."""
    pairs = [
        (big["size"] / small["size"], small, big)
        for small in rows
        for big in rows
        if small["after"]
        and small["after"] >= big["before"] + 0.1  # a clear win, not a lucky one
        and big["size"] > 2 * small["size"]
    ]
    if not pairs:
        return ""
    _, small, big = max(pairs, key=lambda p: (p[0], p[1]["after"]))
    return (
        f"<b>{esc(small['model'])}</b> with HelloWorld ({small['after']:.0%}) scores higher than "
        f"<b>{esc(big['model'])}</b> alone ({big['before']:.0%}), a model "
        f"{big['size'] / small['size']:.1f} times its size."
    )


def bar(r: dict) -> str:
    before, after = r["before"], r["after"] or r["before"]
    told = f"Tokens per question: {r['tokens'][0]:,} alone"
    if r["gap"]:
        told = (
            f"{readme.points(r['gap']).replace(' (', ' points, 95% interval ').rstrip(')')}. {told}"
        )
        told += f", {r['tokens'][1]:,} with HelloWorld."
        told += "" if r["voted"] else " Without voting, which is not measured yet."
        jump = f"<span>{before:.0%}</span><b>{after:.0%}</b>"
    else:
        told, jump = f"Measured alone only, for comparison. {told}.", f"<b>{before:.0%}</b>"
    return (
        f'<div class="leap" style="--a:{before:.4f};--b:{after:.4f}"><dt>{esc(r["model"])}<span>'
        f'{r["size"]:.1f}B</span></dt><dd><div class="track"><i></i><i></i></div>'
        f'<p class="jump">{jump}</p><p>{told}</p></dd></div>'
    )


def table(rows: list[dict]) -> str:
    """Benchmarks down, models across, best score of each row marked."""
    rows = [r for r in rows if r["group"] != "exam"]
    models = {r["model"]: r["size"] for r in sorted(rows, key=lambda r: r["size"])}
    heads = "".join(
        f'<th scope="col">{esc(m)}<span>{s:.1f}B</span></th>' for m, s in models.items()
    )
    body = []
    for group in dict.fromkeys(r["group"] for r in rows):
        mine = {r["model"]: r for r in rows if r["group"] == group}
        best = max(round(r["after"] or r["before"], 2) for r in mine.values())
        name, what = readme.NAMES[group]
        cells = []
        for model in models:
            r = mine.get(model)
            if not r:
                cells.append('<td class="none">Not run</td>')
                continue
            top = r["after"] or r["before"]
            under = f"{r['before']:.0%} alone" if r["after"] else "alone"
            mark = ' class="best"' if round(top, 2) == best else ""
            cells.append(f"<td{mark}><b>{top:.0%}</b><span>{under}</span></td>")
        body.append(f'<tr><th scope="row">{name}<span>{what}</span></th>{"".join(cells)}</tr>')
    alone = [m for m in models if not any(r["after"] for r in rows if r["model"] == m)]
    solo = f"We ran {esc(' and '.join(alone))} alone only. " if alone else ""
    return (
        '<div class="versus"><h3>Every model, every benchmark</h3><p>Large numbers are with '
        f"HelloWorld. Small numbers are the same model alone. {solo}The best score in each row is "
        'marked.</p><div class="sheet" tabindex="0" role="region" aria-label="Comparison table">'
        f'<table><thead><tr><th scope="col">Benchmark</th>{heads}</tr></thead>'
        f"<tbody>{''.join(body)}</tbody></table></div></div>"
    )


def chart(rows: list[dict]) -> str:
    tabs, panels = [], []
    for group, what in GROUPS.items():
        mine = [r for r in rows if r["group"] == group]
        if not mine:
            continue
        on = not tabs
        tabs.append(
            f'<button role="tab" id="b-{group}" aria-controls="p-{group}" aria-selected='
            f'"{str(on).lower()}"{"" if on else " tabindex=-1"}>{readme.NAMES[group][0]}</button>'
        )
        tasks = " or ".join(str(n) for n in sorted({r["tasks"] for r in mine}))
        win = wins(mine)
        panels.append(
            f'<article class="score" role="tabpanel" id="p-{group}" aria-labelledby="b-{group}">'
            f"<div><h3>{readme.NAMES[group][0]}</h3><p>{what.format(tasks=tasks)}</p>"
            f"{f'<p class=win>{win}</p>' if win else ''}</div>"
            f"<dl>{''.join(map(bar, mine))}</dl></article>"
        )
    links = (
        '<div class="note"><p>Extra answers cost time and tokens, not money: they run on your own '
        "machine. If an interval includes zero, the change could be luck.</p>"
        f'<p><a href="{REPO}/blob/main/docs/benchmark.md">Read the method and its limits</a>, or '
        f'<a href="{REPO}/tree/main/benchmarks/results">every answer the models gave</a>.</p></div>'
    )
    key = '<p class="legend"><span>Model alone</span><span>Added by HelloWorld</span></p>'
    return (
        f'<div class="bench"><div role="tablist" aria-label="Benchmark">{"".join(tabs)}'
        f'</div>{key}</div><div class="race">{"".join(panels)}</div>{table(rows)}{links}'
    )


def largest(rows: list[dict]) -> dict | None:
    """The largest gap on the first public benchmark in the list."""
    public = [r for r in rows if r["group"] != "exam" and r["gap"]]
    first = [r for r in public if r["group"] == public[0]["group"]]
    return max(first, key=lambda r: r["after"] - r["before"], default=None)


def claim(rows: list[dict]) -> str:
    row = largest(rows)
    if not row:
        return "Measured, not promised"
    return f"From {row['before']:.0%} to {row['after']:.0%}, same model"


def claim_note(rows: list[dict]) -> str:
    row = largest(rows)
    if not row:
        return "Every model we measured is below."
    name = readme.NAMES[row["group"]][0]
    told = f"That is {row['model']} on {row['tasks']} problems from {name}, our largest gain."
    strict = next((r for r in rows if r["group"] == "hidden" and r["model"] == row["model"]), None)
    if strict and row["group"] == "given":  # the easier score never stands alone
        told += (
            f" On stricter tests that nothing sees in advance, it goes from {strict['before']:.0%} "
            f"to {strict['after']:.0%}."
        )
    return f"{told} The model itself never changes."


def demo(library: Library) -> dict[str, str]:
    """A recorded run, shown step by step."""
    d = json.loads((HERE / "demo.json").read_text(encoding="utf-8"))
    card, answers = library.cards[d["card"]], d["answers"]
    same = sum(a["same"] for a in answers)
    beats = [
        (
            "You ask",
            "A normal question from your editor, chat app or agent. Nothing changes there.",
            "One question",
        ),
        (
            "A card goes along",
            f"HelloWorld finds the note that fits and adds it. This one costs {card.tokens} "
            "tokens. If nothing fits, nothing is added.",
            "One question, one card",
        ),
        (
            "The model tries again",
            f"It writes {len(answers)} answers, some straight away and some after reasoning. "
            "If they do not agree enough, it writes eight more.",
            f"{len(answers)} answers",
        ),
        (
            "Every answer runs",
            "They run in a sandbox with no network, on your examples and on new inputs. "
            "No AI judges another AI.",
            f"What each one returns for {d['probe']}",
        ),
        (
            "Agreement wins",
            "Wrong programs fail in different ways. Right ones behave the same. Here "
            f"{same} of {len(answers)} agree, and that answer passes all our hidden tests. "
            "The first try was wrong.",
            f"{same} of {len(answers)} agree",
        ),
    ]
    tries = "".join(
        f'<div class="try{" with" * a["same"]}{" pick" * (i == d["pick"])}" style="--i:{i}">'
        f"<pre><code>{esc(a['code'].strip())}</code></pre><p>{esc(a['returns'])}</p></div>"
        for i, a in enumerate(answers)
    )
    stage = (
        f'<div><p class="asks">{esc(d["ask"])}</p></div><div class="tries">{tries}</div>'
        f'<div><p class="hint"><b>{esc(card.title)}</b>{esc(re.sub("[`*]", "", card.when or ""))}'
        '</p><p class="tally"><span></span><svg viewBox="0 0 24 24"><path d="m5 12.5 4.5 4.5L19 '
        '7.5"/></svg></p></div>'
    )
    return {
        "beats": "\n".join(
            f'<li data-say="{esc(say)}"><h3>{title}</h3><p>{esc(text)}</p></li>'
            for title, text, say in beats
        ),
        "stage": stage,
        "demo_model": esc(d["model"]),
    }


def terms() -> str:
    """Real, recorded terminal output: commands, then ---, then what was printed."""
    data = json.loads((HERE / "terms.json").read_text(encoding="utf-8"))
    return json.dumps(data, ensure_ascii=False).replace("</", "<\\/")


def frame(people: list[dict], stars: int, here: str) -> dict[str, str]:
    """The parts both pages share: icons, menu and footer."""
    home = "" if here == "index" else "index.html"
    places = [
        (f"{home}#how", "How it works"),
        (f"{home}#results", "Results"),
        (f"{home}#cards", "Cards"),
        (f"{home}#join", "Community"),
        ("leaderboard.html", "Leaderboard"),
    ]
    links = "".join(
        f'<a href="{to}"{" aria-current=page" * (to == f"{here}.html")}>{name}</a>'
        for to, name in places
    )
    mark = '<svg viewBox="0 0 32 32" aria-hidden="true"><path d="M8 7v18M8 16h10M18 7v18M23 25h4"/></svg>'  # noqa: E501
    return {
        "repo": REPO,
        "hub": HUB,
        "ollama": OLLAMA,
        "people": str(len(people)),
        "head": (HERE / "head.html").read_text(encoding="utf-8").strip(),
        "sprite": (HERE / "sprite.svg").read_text(encoding="utf-8"),
        "nav": f'<nav class="bar" aria-label="Main"><span class="brand">'
        f'<a class="mark" href="{home or "#top"}">{mark}HelloWorld</a>'
        f'<a class="by" href="{LAB}">by Innox Labs</a></span>'
        f'<span class="links">{links}</span><details class="menu">'
        '<summary aria-label="Menu"><svg aria-hidden="true"><use href="#i-menu"/></svg></summary>'
        f'<div>{links}</div></details><a class="gh" href="{REPO}" aria-label="GitHub, {stars} '
        'stars"><svg class="solid" aria-hidden="true"><use href="#i-github"/></svg>GitHub<span>'
        f'<svg aria-hidden="true"><use href="#i-star"/></svg>{stars}</span></a></nav>',
        "footer": '<footer><p class="sign" aria-hidden="true">Hello, World</p><p class="maker">'
        f'HelloWorld is made by <a href="{LAB}">Innox Labs</a> and {len(people)} contributors.</p>'
        '<p class="links">'
        f'<a href="{REPO}">GitHub</a><a href="leaderboard.html">Leaderboard</a>'
        f'<a href="{REPO}/blob/main/CONTRIBUTING.md">Contributing</a>'
        f'<a href="{REPO}/issues/365">Roadmap</a><a href="{PYPI}">PyPI</a>'
        f'<a href="{HUB}">Hugging Face</a><a href="{OLLAMA}">Ollama</a>'
        f'<a href="{REPO}/blob/main/docs/benchmark.md">Benchmark method</a>'
        f'<a href="{REPO}/blob/main/CODE_OF_CONDUCT.md">Code of conduct</a>'
        "<span>Photos come from GitHub profiles</span></p></footer>",
    }


def share(page: str, here: str) -> str:
    """What search engines and chat apps show for a link. Uses the page's own title and words."""
    title = re.search(r"<title>(.*?)</title>", page)[1]
    words = re.search(r'<meta name="description" content="(.*?)">', page)[1]
    picture = f"{SITE}media/share.png"
    tags = {
        "og:type": "website",
        "og:site_name": "HelloWorld",
        "og:url": SITE + PAGES[here],
        "og:title": title,
        "og:description": words,
        "og:image": picture,
        "og:image:width": "1280",
        "og:image:height": "640",
        "og:image:alt": "HelloWorld: make small models code better",
    }
    lines = [f'<link rel="canonical" href="{SITE}{PAGES[here]}">']
    lines += [f'<meta property="{name}" content="{value}">' for name, value in tags.items()]
    lines.append('<meta name="twitter:card" content="summary_large_image">')
    if here == "index":
        video = {
            "@context": "https://schema.org",
            "@type": "VideoObject",
            "name": "HelloWorld demo",
            "description": html.unescape(words),
            "thumbnailUrl": picture,
            "contentUrl": f"{SITE}media/demo.mp4",
            "uploadDate": "2026-12-27",
            "duration": "PT1M31S",
        }
        lines.append(f'<script type="application/ld+json">{json.dumps(video)}</script>')
    return "\n".join(lines)


KINDS = {  # as in tree.js
    "cherry": ("Himalayan cherry", "#f7a8c4"),
    "chilaune": ("Chilaune", "#35c573"),
    "gurans": ("Rhododendron", "#e4364f"),
}


def month(text: str) -> str:
    return datetime.date.fromisoformat(f"{text}-01").strftime("%B %Y")


def leaderboard(board: dict) -> dict[str, str]:
    forest = json.loads((ROOT / "community/forest.json").read_text(encoding="utf-8"))
    keepers = {name.lower() for name in forest["maintainers"]}
    racing = [p for p in board["people"] if p["login"].lower() not in keepers]
    kept = [p for p in board["people"] if p["login"].lower() in keepers]
    now = board["updated"][:7]
    months = sorted({m for p in racing for m in p["months"]} - {now}, reverse=True)
    periods = [("", "All time"), (now, "This month"), *((m, month(m)) for m in months[:6])]
    planted = [t for t in forest["trees"] if t.get("planted")]
    for tree in planted:
        missing = {"login", "month", "kind", "place", "lat", "lng"} - tree.keys()
        if missing or tree["kind"] not in KINDS:
            raise SystemExit(f"community/forest.json: check {tree.get('login')}: {missing}")
    year, first = map(int, max(forest["starts"], now).split("-"))
    ahead = [f"{year + (first - 1 + i) // 12}-{(first - 1 + i) % 12 + 1:02}" for i in range(12)]
    plots = [*planted[-33:], *({"month": m} for m in ahead for _ in range(3))][:36]
    ranks = "".join(
        f'<li class="rank" data-at="{i}"><span class="at"></span>'
        f'<a href="https://github.com/{esc(p["login"])}"><img src="https://avatars.githubusercon'
        f'tent.com/u/{p["id"]}?v=4&amp;s=96" alt="" width="96" height="96" loading="lazy">'
        f'<span>{esc(p["login"])}</span></a><span class="m"></span><span class="r"></span>'
        '<span class="p">0</span></li>'
        for i, p in enumerate(racing)
    )
    count = len(planted)
    data = {
        "people": racing,
        "trees": planted,
        "plots": plots,
        "card_form": forest["card_form"],
        "sample": "octocat",
    }
    return {
        "starts": month(forest["starts"]),
        "updated": datetime.date.fromisoformat(board["updated"]).strftime("%-d %B %Y"),
        "periods": "".join(
            f'<button type="button" data-month="{m}" aria-pressed="{str(not m).lower()}">'
            f"{name}</button>"
            for m, name in periods
        ),
        "ranks": ranks,
        "maintainers": " ".join(
            f"{esc(p['login'])} looks after the project, with "
            f"{sum(r for _, r in p['months'].values())} reviews so far, and does not compete."
            for p in kept
        ),
        "species": "".join(
            f'<label style="--k:{tint}"><input type="radio" name="kind" value="{key}"'
            f"{' checked' * (key == 'cherry')}><span>{name}</span></label>"
            for key, (name, tint) in KINDS.items()
        ),
        "forest_title": f"{count} tree{'s' * (count != 1)} and growing"
        if count
        else "This forest is waiting for you",
        "forest_text": "Point at a tree to see whose it is, or at a seedling to see its month."
        if count
        else f"Every seedling is a place for a future winner. The first three trees belong to "
        f"{month(forest['starts'])}.",
        "areas": "".join(
            f'<li><a href="https://www.openstreetmap.org/?mlat={a["lat"]}&amp;mlon={a["lng"]}#map='
            f'14/{a["lat"]}/{a["lng"]}"><svg aria-hidden="true"><use href="#i-pin"/></svg><div><b>'
            f"{esc(a['name'])}</b><span>Suits {esc(' and '.join(a['species']))}</span></div>"
            '<svg aria-hidden="true"><use href="#i-arrow"/></svg></a></li>'
            for a in forest["areas"]
        ),
        "data": json.dumps(data, ensure_ascii=False).replace("</", "<\\/"),
    }


def stamp(page: str) -> str:
    """Add a fingerprint to our own files, so browsers never mix old and new versions."""
    return re.sub(
        r'(href|src)="([\w-]+\.(?:css|js))"',
        lambda m: f'{m[1]}="{m[2]}?v={hashlib.sha256((HERE / m[2]).read_bytes()).hexdigest()[:8]}"',
        page,
    )


def main() -> None:
    library = Library()
    people = json.loads((HERE / "contributors.json").read_text(encoding="utf-8"))
    tabs, panels = shelves(library)
    rows = readme.scores()
    board = json.loads((HERE / "leaderboard.json").read_text(encoding="utf-8"))
    page = Template((HERE / "template.html").read_text(encoding="utf-8")).substitute(
        share="$share",
        **frame(people, board["stars"], "index"),
        wall=wall(people),
        programs=programs(people),
        cards=len(library.cards),
        verified=sum(map(library.is_verified, library.cards.values())),
        tabs=tabs,
        shelves=panels,
        claim=claim(rows),
        claim_note=esc(claim_note(rows)),
        chart=chart(rows),
        terms=terms(),
        **demo(library),
    )
    page = page.replace("$share", share(page, "index"), 1)
    shutil.rmtree(OUT, ignore_errors=True)
    OUT.mkdir()
    (OUT / "index.html").write_text(stamp(page), encoding="utf-8")
    second = Template((HERE / "leaderboard.html").read_text(encoding="utf-8")).substitute(
        share="$share", **frame(people, board["stars"], "leaderboard"), **leaderboard(board)
    )
    second = second.replace("$share", share(second, "leaderboard"), 1)
    (OUT / "leaderboard.html").write_text(stamp(second), encoding="utf-8")
    for name in (
        "style.css",
        "leaderboard.css",
        "shared.js",
        "app.js",
        "tree.js",
        "leaderboard.js",
    ):
        shutil.copy(HERE / name, OUT / name)
    for name in ("fonts", "media"):
        shutil.copytree(HERE / name, OUT / name)
    urls = "".join(f"<url><loc>{SITE}{path}</loc></url>" for path in PAGES.values())
    (OUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>'
        f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n'
    )
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}sitemap.xml\n")
    print(f"Built _site/index.html ({len(page) // 1024} KB)")


if __name__ == "__main__":
    main()
