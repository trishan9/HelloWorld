<p align="center"><img src="docs/images/banner.svg" width="840" alt="HelloWorld"></p>

# Contributing

Everyone is welcome, including first-time contributors. HelloWorld has several parts, and each has a short guide with its files, some first tasks and how to test your change. You only need the guide for the part you pick.

| I want to help with... | You need | Start here |
|---|---|---|
| **A small program** in any language | A browser, 5 minutes | [Your first pull request](#your-first-pull-request) |
| **Knowledge:** a card, a language, an error message | Docker (not for error messages) | [Knowledge guide](docs/contributing/knowledge.md) |
| **Our model:** check answers, make data, train | A text editor to check; a Mac with Apple silicon to train | [Model guide](docs/contributing/model.md) |
| **The engine:** voting, search, sandbox, servers | Python; Docker and Ollama to try it fully | [Engine guide](docs/contributing/engine.md) |
| **Benchmarks:** measure a model, write a task | Docker; a local model to measure one | [Benchmark guide](docs/contributing/benchmarks.md) |
| **The website and docs** | A browser and uv | [Website guide](docs/contributing/website.md) |

**Not sure what to pick?** Look at the [good first issues](https://github.com/trishan9/HelloWorld/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22), or at the [roadmap](https://github.com/trishan9/HelloWorld/issues/365) for the bigger picture. You do not need to wait to be assigned: write a short comment and start.

Found a mistake but have no time to fix it? [Open an issue](https://github.com/trishan9/HelloWorld/issues/new/choose). That helps too.

## Your first pull request

You can do this in the browser, with nothing installed:

1. Open [programs/](programs) and choose **Add file > Create new file**.
2. Name it `<Language>/<your-program>`, for example `Lua/hello.lua`, and write a small program that you like.
3. Choose **Commit changes**, then **Propose changes**, then **Create pull request**.

That is all. Once it is merged and GitHub counts you as a contributor, your photo appears on the [website](https://trishan9.github.io/HelloWorld/), and pointing at it opens your program in the editor there.

## How the project fits together

```mermaid
flowchart LR
    knowledge["Knowledge<br>knowledge/"] --> engine["Engine<br>src/helloworld/"]
    engine --> bench["Benchmarks<br>benchmarks/"]
    engine --> model["Our model<br>model/"]
    model --> bench
    bench --> site["Website and README<br>site/"]
    knowledge --> site
    programs["Programs<br>programs/"] --> site
```

- The **engine** sits between an app and a small AI model. It adds a fitting note from the **knowledge**, runs the model's answers, and picks the one most of them agree on.
- **Our model** learns from the answers the engine picked.
- The **benchmarks** measure whether any of this helps.
- The **website** shows the results, the cards and the people.

A few words you will meet:

| Word | Meaning |
|---|---|
| Card | A short note that teaches one idea, with an example that has been run |
| Guide | One language or framework, and all its cards |
| Sandbox | A locked-down Docker container with no network, where all generated code runs |
| Vote | Writing several answers, running them all, and keeping what most agree on |
| Adapter | A small settings file that says which cards help one model |
| Practice and exam | Two halves of a benchmark: one to try things on, one to report |

## Set up

Skip this for changes you make in the browser. Install [uv](https://docs.astral.sh/uv/) and, for anything that runs code, Docker. Then fork the repository and:

```bash
git clone https://github.com/<your-name>/HelloWorld.git
```

```bash
cd HelloWorld && uv sync
```

```bash
git switch -c my-change
```

Before you send Python code, this runs the same style checks and tests as we do:

```bash
uv run ruff format && uv run ruff check && uv run helloworld check && uv run pytest
```

## Add a program

Put it in `programs/<Language>/`. It should run on its own, contain no passwords or personal data, and be your own work. File names must differ by more than upper and lower case, because macOS and Windows treat `Hello.go` and `hello.go` as the same file. Do not add compiled files.

## Pull requests

Keep each pull request to one topic, and say what changed and why. After you open it, the checks run by themselves: format, tests, and every card in the sandbox. If one is red, its log says what to fix, and you can push again to the same branch. Then a maintainer reads it.

- **AI-assisted work is fine** if you have run it, understand it and can answer questions about it.
- **Results are reported as they are,** also when a change did not help.
- **Your work stays yours** and is shared under the [MIT licence](LICENSE). You confirm that you have the right to share it.
- Everyone follows the [code of conduct](CODE_OF_CONDUCT.md). Report security problems [privately](SECURITY.md), not in an issue.

Stuck? Open the pull request as a draft and ask there, or ask in [Discussions](https://github.com/trishan9/HelloWorld/discussions). A half-finished change with a question is welcome. If you contribute often and enjoy reviewing, ask to become a maintainer.

## Points, perks and trees

Every merged pull request is worth 10 points on the [leaderboard](https://trishan9.github.io/HelloWorld/leaderboard.html), and every review of someone else's merged pull request is worth 5. A card, a fix and a benchmark result all count the same.

From January 2027, the top three of each month get a tree planted in Nepal in their name, a card of it by email, and a digital perk. [How it works](community/README.md).

Make each pull request useful on its own. One good card is worth more to everyone than ten that change a space, and those are closed without points.
