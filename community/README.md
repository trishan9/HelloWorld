# Leaderboard, perks and trees

The [leaderboard](https://trishan9.github.io/HelloWorld/leaderboard.html) counts two things, for each month (UTC):

| Contribution | Points |
|---|---|
| Your pull request was merged | 10 |
| You reviewed someone else's merged pull request | 5, once per pull request |

The three people with the most points when a month ends win. On a tie, more merged pull requests wins. Maintainers are listed but do not compete. Pull requests that only exist to collect points, such as single-space edits, are closed and do not count.

Winners get a tree in Nepal in their name, a digital perk that we tell them about privately, and a card of their tree by email. The first month is January 2027.

**Your email address is used for the card and the perk only.** It is never written into this repository.

## For maintainers: from winner to tree

1. When the month is over, take the top three from the leaderboard.
2. Choose a spot. The areas in [forest.json](forest.json) are proposals. Before planting, get a yes from whoever looks after the land: the Division Forest Office, the community forest user group, or the municipality. Ask which species they want there.
3. Plant it, and write down the date and the position from a phone.
4. Add the tree to `trees` in [forest.json](forest.json). Only add trees that are in the ground:

   ```json
   {"month": "2027-01", "login": "ada", "kind": "cherry", "planted": "2027-02-06",
    "place": "Godawari, Lalitpur", "lat": 27.5971, "lng": 85.3790}
   ```

   `kind` is `cherry`, `chilaune` or `gurans`. Once merged, the tree appears in the forest and its age counts up by itself.
5. Open `leaderboard.html?tree=ada`, choose **Download this card**, then write the email:

   ```bash
   uv run python community/send_card.py ada ~/Downloads/helloworld-tree-ada.png ada@example.com
   ```

   This only writes a draft. Add `--send` to send it through your own mail server.

To let winners type their address on the page, put the address of a form service that accepts JSON in `card_form`. Until then the page does not ask for one.
