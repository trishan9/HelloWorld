"""Email a monthly winner their tree card. For maintainers, run by hand.

Without --send it only writes a draft you can open in your mail app:
uv run python community/send_card.py ada helloworld-tree-ada.png ada@example.com

With --send it goes out through your own mail server, set in the environment:
SMTP_HOST, SMTP_PORT (587), SMTP_USER, SMTP_PASSWORD and MAIL_FROM.

Never commit a winner's email address. Drafts go to community/outbox/, which git ignores.
"""

from __future__ import annotations

import argparse
import datetime
import html
import json
import os
import smtplib
import ssl
from email.message import EmailMessage
from pathlib import Path

HERE = Path(__file__).parent
SITE = "https://trishan9.github.io/HelloWorld/leaderboard.html"
KINDS = {"cherry": "Himalayan cherry", "chilaune": "Chilaune", "gurans": "Rhododendron"}


def find_tree(login: str, forest: dict) -> dict:
    for tree in forest["trees"]:
        if tree["login"].lower() == login.lower():
            if not tree.get("planted"):
                raise SystemExit(f"{login}'s tree has no planting date. Send it once it stands.")
            return tree
    raise SystemExit(f"{login} has no tree in community/forest.json")


def compose(tree: dict, card: bytes, to: str, sender: str) -> EmailMessage:
    month = datetime.date.fromisoformat(f"{tree['month']}-01").strftime("%B %Y")
    planted = datetime.date.fromisoformat(tree["planted"]).strftime("%d %B %Y").lstrip("0")
    lat, lng = tree["lat"], tree["lng"]
    where = f"https://www.openstreetmap.org/?mlat={lat}&mlon={lng}#map=17/{lat}/{lng}"
    page = f"{SITE}?tree={tree['login']}"
    lines = [
        f"Hello {tree['login']},",
        f"You were one of the top three contributors to HelloWorld in {month}. Thank you.",
        f"A {KINDS[tree['kind']]} now stands in Nepal in your name. It was planted on {planted} "
        f"at {tree['place']}.",
        f"See the place on a map: {where}",
        f"Your tree and its age, any time: {page}",
        "Your card is attached. Share it if you like.",
        "The HelloWorld team",
    ]
    message = EmailMessage()
    message["Subject"] = "Your tree is in the ground"
    message["From"], message["To"] = sender, to
    message.set_content("\n\n".join(lines))
    body = "".join(f"<p>{html.escape(line)}</p>" for line in lines)
    body = body.replace(html.escape(where), f'<a href="{html.escape(where)}">open the map</a>')
    body = body.replace(html.escape(page), f'<a href="{html.escape(page)}">open your tree</a>')
    message.add_alternative(
        '<div style="font:16px/1.6 sans-serif;color:#06331f;max-width:640px">'
        '<img src="cid:card" alt="Your tree card" style="width:100%;border-radius:12px">'
        f"{body}</div>",
        subtype="html",
    )
    name = f"helloworld-tree-{tree['login']}.png"
    message.get_payload()[1].add_related(card, "image", "png", cid="<card>")
    message.add_attachment(card, maintype="image", subtype="png", filename=name)
    return message


def main() -> None:
    parser = argparse.ArgumentParser(description="Email a winner their tree card")
    parser.add_argument("login")
    parser.add_argument("card", type=Path, help="the PNG saved from the leaderboard page")
    parser.add_argument("to", help="the winner's email address")
    parser.add_argument("--send", action="store_true", help="send it, instead of writing a draft")
    args = parser.parse_args()
    forest = json.loads((HERE / "forest.json").read_text(encoding="utf-8"))
    card = args.card.read_bytes()
    if not card.startswith(b"\x89PNG"):
        raise SystemExit(f"{args.card} is not a PNG picture")
    sender = os.environ.get("MAIL_FROM", "helloworld@example.com")
    message = compose(find_tree(args.login, forest), card, args.to, sender)
    if not args.send:
        out = HERE / "outbox" / f"{args.login}.eml"
        out.parent.mkdir(exist_ok=True)
        out.write_bytes(bytes(message))
        print(f"Draft written to {out}. Nothing was sent.")
        return
    needed = ("SMTP_HOST", "SMTP_USER", "SMTP_PASSWORD", "MAIL_FROM")
    missing = [name for name in needed if name not in os.environ]
    if missing:
        raise SystemExit(f"Set {', '.join(missing)} first")
    with smtplib.SMTP(os.environ["SMTP_HOST"], int(os.environ.get("SMTP_PORT", 587))) as server:
        server.starttls(context=ssl.create_default_context())
        server.login(os.environ["SMTP_USER"], os.environ["SMTP_PASSWORD"])
        server.send_message(message)
    print(f"Sent to {args.login}.")


if __name__ == "__main__":
    main()
