"""Refresh site/leaderboard.json: merged pull requests and reviews per person and month.

Needs a GitHub token, because this uses the GraphQL API:
GITHUB_TOKEN=$(gh auth token) uv run python site/leaderboard.py
"""

import datetime
import json
import os
import urllib.request
from pathlib import Path

REPO = os.environ.get("GITHUB_REPOSITORY", "trishan9/HelloWorld")
OUT = Path(__file__).with_name("leaderboard.json")
QUERY = """query($owner: String!, $name: String!, $after: String) {
  repository(owner: $owner, name: $name) {
    stargazerCount forkCount
    pullRequests(first: 100, after: $after, states: MERGED) {
      pageInfo { hasNextPage endCursor }
      nodes {
        mergedAt
        author { login ... on User { databaseId } }
        reviews(first: 50) { nodes { submittedAt author { login ... on User { databaseId } } } }
      }
    }
  }
}"""


def ask(after: str | None) -> dict:
    owner, name = REPO.split("/")
    body = {"query": QUERY, "variables": {"owner": owner, "name": name, "after": after}}
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        json.dumps(body).encode(),
        {"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "User-Agent": "helloworld-site"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        answer = json.load(response)
    if "errors" in answer:
        raise SystemExit(f"GitHub said: {answer['errors'][0]['message']}")
    return answer["data"]["repository"]


def tally(pulls: list[dict]) -> list[dict]:
    """Per person: id, and for each month [merged pull requests, pull requests reviewed]."""
    people: dict[str, dict] = {}

    def add(who: dict | None, when: str, place: int) -> None:
        if who and who.get("databaseId"):  # deleted accounts and bots have none
            person = people.setdefault(who["login"], {"id": who["databaseId"], "months": {}})
            person["months"].setdefault(when[:7], [0, 0])[place] += 1

    for pull in pulls:
        author = pull["author"]
        add(author, pull["mergedAt"], 0)
        first = {}
        for review in pull["reviews"]["nodes"]:
            who = review["author"]
            if who and review["submittedAt"] and who["login"] != (author or {}).get("login"):
                first.setdefault(who["login"], review)
        for review in first.values():
            add(review["author"], review["submittedAt"], 1)
    return [{"login": login, **p} for login, p in sorted(people.items())]


def main() -> None:
    pulls, after = [], None
    while True:
        repo = ask(after)
        pulls += repo["pullRequests"]["nodes"]
        page = repo["pullRequests"]["pageInfo"]
        if not page["hasNextPage"]:
            break
        after = page["endCursor"]
    data = {
        "updated": datetime.datetime.now(datetime.UTC).date().isoformat(),
        "stars": repo["stargazerCount"],
        "forks": repo["forkCount"],
        "merged": len(pulls),
        "people": tally(pulls),
    }
    OUT.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
    print(f"{len(data['people'])} people, {len(pulls)} merged pull requests")


if __name__ == "__main__":
    main()
