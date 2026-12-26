"""MCP server: six small tools, worded for models that are easily confused."""

from __future__ import annotations

from mcp.server.mcpserver import MCPServer

from . import sandbox
from .cards import Library
from .checks import python_tests
from .errors import diagnose
from .search import Index

INSTRUCTIONS = (
    "Tested programming knowledge. Before coding in an unfamiliar language call "
    "learn_language. Before using an unfamiliar API call search_knowledge, then "
    "get_knowledge. After writing code call run_code or run_tests and fix what fails."
)
MAX_CODE = 100_000


def build_server(library: Library | None = None) -> MCPServer:
    library = library or Library()
    index = Index(library)
    names = ", ".join(library.guides)
    server = MCPServer("helloworld", instructions=INSTRUCTIONS)

    def guarded(action):
        """Return problems as text the model can act on, not as protocol errors."""
        try:
            return action()
        except KeyError as exc:
            return f"Error: {exc.args[0]}"
        except (ValueError, sandbox.SandboxError) as exc:
            return f"Error: {exc}"

    @server.tool(
        description="Learn a language in short steps, starting with step 1. For 'algorithms' or "
        f"'machine-learning', lists which technique to use when. One of: {names}"
    )
    def learn_language(language: str, step: int = 1) -> str:
        return guarded(lambda: library.learn(language, step))

    @server.tool(description="Find knowledge cards by keywords. Returns card ids and titles.")
    def search_knowledge(query: str, language: str = "") -> str:
        def action():
            cards = index.search(query, language or None, 5)
            return "\n".join(f"{c.id}: {c.title}" for c in cards) or "No matching cards."

        return guarded(action)

    @server.tool(description="Read one card by its id, for example python/batched.")
    def get_knowledge(card_id: str) -> str:
        card = library.cards.get(card_id)
        if card is None:
            return f"Error: no card '{card_id}'. Use search_knowledge to find ids."
        return f"{card.render()}\nSource: {card.source}"

    @server.tool(description="Explain a compiler or runtime error and suggest a fix.")
    def analyze_error(error_text: str, language: str = "") -> str:
        def action():
            found = diagnose(error_text, library.guide(language).id if language else None)
            return f"{found.category}: {found.message}\n{found.advice}"

        return guarded(action)

    @server.tool(description=f"Run one complete program in a sandbox. Language is one of: {names}")
    def run_code(language: str, code: str) -> str:
        def action():
            if len(code) > MAX_CODE:
                raise ValueError("code is too long")
            guide = library.guide(language)
            result = sandbox.run(guide, {guide.file: code})
            if result.success:
                return f"OK\n{result.stdout[-4000:]}"
            if result.timed_out:
                return f"FAILED: still running after {guide.timeout} seconds"
            raw = (result.stderr or result.stdout).strip()[-2000:]
            hint = diagnose(raw, guide.id)
            return f"FAILED\n{raw}" + (f"\nHint: {hint.advice}" if hint.known else "")

        return guarded(action)

    @server.tool(
        description="Test Python code. `tests` holds test_* functions with plain asserts "
        "that import from `solution`."
    )
    def run_tests(code: str, tests: str) -> str:
        def action():
            if len(code) + len(tests) > MAX_CODE:
                raise ValueError("code is too long")
            result = python_tests(library.guide("python"), tests)(code)
            return "PASSED" if result.passed else f"FAILED\n{result.feedback}"

        return guarded(action)

    @server.resource("helloworld://guides")
    def guides() -> str:
        """Every available language and framework."""
        return "\n".join(f"{g.id}: {g.name}" for g in library.guides.values())

    @server.prompt()
    def coding_workflow(task: str, language: str) -> str:
        """Solve a coding task step by step."""
        return (
            f"Task ({language}): {task}\n\n1. Call search_knowledge for the APIs you need.\n"
            "2. Write the complete code.\n3. Call run_code or run_tests.\n"
            "4. If it fails, fix only the cause and run it again."
        )

    return server
