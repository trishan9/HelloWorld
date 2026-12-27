# Contribute to the website and docs

[All the ways to contribute](../../CONTRIBUTING.md)

The [roadmap](https://github.com/trishan9/HelloWorld/issues/365) shows what is needed most. Open issues for this part: [website](https://github.com/trishan9/HelloWorld/issues?q=is%3Aissue+is%3Aopen+label%3Awebsite).

You need only [uv](https://docs.astral.sh/uv/) and a browser. The [website](https://helloworld.innoxlabs.ai/) is plain HTML, CSS and JavaScript, put together by one Python script. Its numbers, cards and photos come from this repository, so nothing is updated by hand.

```bash
uv run python site/build.py && open _site/index.html
```

On Linux, use `xdg-open` instead of `open`.

| I want to change... | File |
|---|---|
| Words and layout of the first page | [site/template.html](../../site/template.html) |
| The leaderboard and the forest | [site/leaderboard.html](../../site/leaderboard.html), [leaderboard.js](../../site/leaderboard.js), [tree.js](../../site/tree.js) |
| Colours, type and spacing | [site/style.css](../../site/style.css), [leaderboard.css](../../site/leaderboard.css) |
| The editor and other moving parts | [site/app.js](../../site/app.js), [shared.js](../../site/shared.js) |
| The menu and the footer | [site/build.py](../../site/build.py) |
| Pictures in the README | [site/images.py](../../site/images.py) draws them; screenshots are in [docs/images/screens/](../images/screens) |
| The demo video, its captions and the picture shown when someone shares a link | [site/media/](../../site/media) |
| How points and trees work | [community/README.md](../../community/README.md) |

## Good first tasks

- Follow [the quick start](../../README.md#quick-start) or [an integration guide](../integrations.md) on your computer, and fix whatever confused you. Windows and Linux are especially welcome.
- Use the website with only a keyboard, or with a screen reader, and fix what does not work.
- Explain a word that a beginner would not know.

## Before you send it

- Look at the page at phone, tablet and desktop width.
- Check that everything can be reached with the Tab key, and that the page still works with reduced motion turned on.
- Add before and after screenshots to the pull request.
- If you changed `site/images.py` or a result, draw the pictures again. A test checks that they are current:

```bash
uv run python site/images.py && uv run pytest tests/test_readme.py
```

In `README.md`, links must start with `https://`, because the same text is shown on the package's page. Other documents can use relative links.
