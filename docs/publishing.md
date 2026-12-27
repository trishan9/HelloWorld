# Publishing

For the project owner, in this order. Each step needs an account that only the owner should hold. Replace `YOUR_NAME` with your user name on that site.

| Step | Where people find it | Needs |
|---|---|---|
| 1. Code | GitHub | Nothing new |
| 2. Website | GitHub Pages | One repository setting |
| 3. Python package, which holds the adapter | [PyPI](https://pypi.org/project/helloworld-ai/) | PyPI account |
| 4. MCP server | [MCP registry](https://modelcontextprotocol.io/registry/quickstart) | Step 3 |
| 5. Our model, wag-kodr | Hugging Face, Ollama | An account on each |
| 6. Benchmark results | This repository, and the places below | Step 1 |
| 7. Being found | Trendshift, GitHub Trending, lists, forums | Steps 1 to 4 |

The Claude Code plugin and skill need no step: they work once the code is on `main`.

**Published so far:** the website, `helloworld-ai` on PyPI, `io.github.trishan9/helloworld` in the MCP registry, and wag-kodr on [Hugging Face](https://huggingface.co/trishan9/wag-kodr) and [Ollama](https://ollama.com/trishan9/wag-kodr). For a new version, repeat steps 3 and 4 with a new number, because PyPI never accepts the same one twice. The same tag also makes a [release page](https://github.com/trishan9/HelloWorld/releases) that names everyone who helped.

## 1. Code

Wait until no benchmark is running, so that the results you commit are complete.

```bash
git add -A
```

```bash
git commit -m "HelloWorld 2.0"
```

```bash
git push -u origin helloworld-2.0
```

```bash
gh pr create --base main --title "HelloWorld 2.0" --body "Makes small AI models better at code. See README.md."
```

Merge it when every check is green. Use a merge commit, so that every contributor's history stays.

## 2. Website

Do this before you merge. In the repository, open **Settings**, then **Pages**, and choose **GitHub Actions** as the source. The website is rebuilt on every change to `main` and once a day.

## 3. Python package

1. On PyPI, open **Your account**, then **Publishing**, and add a pending publisher: project `helloworld-ai`, owner `trishan9`, repository `HelloWorld`, workflow `release.yml`, environment `pypi`. This does not reserve the name, so go on soon.
2. Check that the version is the same in `pyproject.toml`, `src/helloworld/__init__.py`, and `server.json` (twice).
3. On `main`, push a tag with that version:

```bash
git switch main && git pull && git tag v2.0.0a2 && git push origin v2.0.0a2
```

## 4. MCP registry

The registry checks that the package's README on PyPI names the server, which ours does in a comment at the end. Install [mcp-publisher](https://modelcontextprotocol.io/registry/quickstart), then:

```bash
mcp-publisher login github
```

```bash
mcp-publisher publish
```

## 5. Our model

What to say about it: it writes 30 to 40% fewer tokens than its base model, with no clear change in accuracy. It is not more accurate. The model page says so too.

### Hugging Face

1. Create an account and a token with write access.
2. Prepare the folder `model/out/hub`: the weights, the GGUF file, the licence and the model page.

```bash
uv run python model/hub.py
```

3. Install the tool, sign in, and upload about 6 GB. It creates the repository, which is public.

```bash
brew install hf
```

```bash
hf auth login
```

```bash
hf upload YOUR_NAME/wag-kodr model/out/hub .
```

LM Studio finds the GGUF file by itself, and anyone with Ollama can use `ollama run hf.co/YOUR_NAME/wag-kodr`.

### Ollama

Create an account on ollama.com, then:

```bash
ollama signin
```

```bash
ollama cp wag-kodr YOUR_NAME/wag-kodr
```

```bash
ollama push YOUR_NAME/wag-kodr
```

### A page for the model on Ollama

On [the model's page](https://ollama.com/trishan9/wag-kodr), paste the text of [model/OLLAMA.md](../model/OLLAMA.md) into **Readme**. For the one-line summary, use: *A 1.5B coding model that gives short answers: 30 to 40% fewer tokens than its base, with no clear change in accuracy.*

### Run it in the cloud

[The online demo](https://huggingface.co/spaces/trishan9/wag-kodr-demo) is free to host and to use. Hugging Face shares its GPUs between everyone, so each visitor has a few minutes a day. Its files are in [model/space](../model/space). To change it:

```bash
hf upload trishan9/wag-kodr-demo model/space . --type space
```

Programs can use the demo too, within the same daily limit:

```python
from gradio_client import Client

print(Client("trishan9/wag-kodr-demo").predict("Write a Python function add(a, b).", api_name="/chat"))
```

For more visitors you need a server of your own, which costs money. Checked on 27 December 2026:

| Where | What it offers |
|---|---|
| [YetiCloud.AI](https://yeticloud.ai) by DataHub, Kathmandu | GPUs billed in rupees, paid with eSewa or Khalti. No foreign currency needed |
| [CoreValley AI](https://corevalley.ai), Kathmandu | Your model behind a managed address, billed in rupees |
| [Hugging Face](https://huggingface.co/docs/inference-endpoints) | A private address for your model, billed by the minute. It can stop when nobody uses it |

We have not tried these three. The model needs about 4 GB of graphics memory. On any server with an NVIDIA card, vLLM gives it an address that apps can use, with a key you choose:

```bash
vllm serve trishan9/wag-kodr --api-key YOUR_KEY
```

HelloWorld connects to it with `HELLOWORLD_URL` and `HELLOWORLD_API_KEY`. The voting itself runs code in Docker, so keep it on each person's own computer. Do not offer it to strangers on a shared server.

## 6. Benchmark results

Checked on 27 December 2026. Most public code leaderboards for small models no longer take entries:

| Where | Open to us? |
|---|---|
| Our own table, in this repository | Yes. Every answer is public, so anyone can check it |
| wag-kodr's model page on Hugging Face | Yes. Step 5 puts the scores there |
| [EvalPlus](https://github.com/evalplus/evalplus/issues) (HumanEval+, MBPP+) | You can open an issue, but the leaderboard was last updated in December 2024 and recent requests have no reply |
| [Hugging Face benchmark leaderboards](https://huggingface.co/docs/hub/eval-results) | Not with these tests: neither HumanEval nor MBPP is registered there |
| [BigCodeBench](https://github.com/bigcode-project/bigcodebench), [LiveCodeBench](https://github.com/LiveCodeBench/submissions) | No, both repositories are archived |
| [SWE-bench Verified](https://github.com/SWE-bench/experiments) | No. It needs a published paper or report and an academic or research institution |
| [Terminal-Bench](https://huggingface.co/datasets/harborframework/terminal-bench-2.1) | Not yet. It tests agents working in a terminal, and HelloWorld writes single Python functions |

For wag-kodr alone, [the EvalPlus request is written and ready to copy](../model/evalplus-request.md).

EvalPlus counts one answer per problem. Never send a HelloWorld score there as if it were the model alone: name it "model + HelloWorld, up to 48 tries". MBPP questions there also include tests, and HelloWorld runs them.

The most useful next step is a short technical report on arXiv with the method and results. People can then cite and repeat the work.

## 7. Help people find it

Checked on 27 December 2026. No site ranks a project because its page looks good. [GitHub Trending](https://github.com/trending) and [Trendshift](https://trendshift.io/) both look at how fast people take notice, so what counts is many people trying it in the same few days. GitHub does not publish its exact formula.

**Prepare, once**

1. In the repository's **Settings**, under **Social preview**, upload [site/media/share.png](../site/media/share.png). Links to the repository then show our picture.
2. On [Trendshift](https://trendshift.io/), choose **Submit repository** and enter `trishan9/HelloWorld`. It then follows our stars. Its badge shows a rank a project has reached, so add one to the README only when there is one.
3. Pin the repository on your GitHub profile.

**Launch, in one week**

Post when you have a few hours to answer. The replies matter more than the post.

| Where | What to know |
|---|---|
| [Show HN](https://news.ycombinator.com/showhn.html) | Link to the repository, not to the video or the website: it must be something people can try. Say how and why you made it. Asking friends to upvote or comment is not allowed. A small new version is not enough for a second post |
| [r/LocalLLaMA](https://www.reddit.com/r/LocalLLaMA/) | The people who run small models. Read its current rules on promotion and account age first. Lead with the result, its cost and the method |
| [Hugging Face posts](https://huggingface.co/posts) | Link the model and the demo |
| LinkedIn, X, and developer groups in Nepal | The demo video fits here |

**Lists, afterwards**

| List | What it asks for |
|---|---|
| [awesome-local-llm](https://github.com/rafska/awesome-local-llm) | A pull request that says what you add. The closest fit |
| [Ollama's community integrations](https://github.com/ollama/ollama#community-integrations) | A small pull request to its README |
| [awesome-mcp-servers](https://github.com/punkpeye/awesome-mcp-servers) | A listing on [Glama](https://glama.ai/mcp/servers) first, and a link to it from our README or website |
| [awesome-claude-code](https://github.com/hesreallyhim/awesome-claude-code) | Only its web form, one project at a time, at least 14 days old or 100 stars. It says to find users first |

**Every week**

- Answer new issues and pull requests within a day or two. A first-time contributor who is thanked comes back.
- Release small versions often. People who watch the repository see each one.
- Keep a few open issues labelled `good first issue`.

**Never** buy stars, trade them, or ask for them in bulk. It is against [GitHub's rules](https://docs.github.com/en/site-policy/acceptable-use-policies/github-acceptable-use-policies), and people check.
