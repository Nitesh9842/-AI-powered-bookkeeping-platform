"""
main.py
Hellobooks AI Bookkeeping Assistant — interactive CLI entry point.

Usage:
    python main.py              # interactive REPL mode
    python main.py --rebuild    # force rebuild of the FAISS index
    python main.py --query "What is a balance sheet?"
"""

import argparse
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.prompt import Prompt
from rich.rule import Rule
from rich.text import Text

# Load .env before importing anything that reads env vars
load_dotenv()

from src.document_loader import load_documents, chunk_documents
from src.vectorstore import build_index, save_index, load_index, index_exists
from src.rag_pipeline import generate_answer

console = Console()

BANNER = """
██   ██ ███████ ██      ██       ██████  ██████   ██████   ██████  ██   ██ ███████
██   ██ ██      ██      ██      ██    ██ ██   ██ ██    ██ ██    ██ ██  ██  ██
███████ █████   ██      ██      ██    ██ ██████  ██    ██ ██    ██ █████   ███████
██   ██ ██      ██      ██      ██    ██ ██   ██ ██    ██ ██    ██ ██  ██       ██
██   ██ ███████ ███████ ███████  ██████  ██████   ██████   ██████  ██   ██ ███████
"""


def print_banner():
    console.print(Text(BANNER, style="bold cyan"), justify="left")
    console.print(
        Panel(
            "[bold white]AI Bookkeeping Assistant[/bold white]\n"
            "[dim]Powered by OpenRouter + FAISS RAG[/dim]",
            border_style="cyan",
            expand=False,
        )
    )


def setup_index(force_rebuild: bool = False):
    """Load or build the FAISS vector index."""
    if not force_rebuild and index_exists():
        console.print("[green]✔[/green] Loading existing FAISS index from disk…")
        index, chunks = load_index()
    else:
        console.print("[yellow]⚙[/yellow]  Building FAISS index from knowledge base…")
        documents = load_documents("knowledge_base")
        if not documents:
            console.print(
                "[red]✘ No documents found in knowledge_base/. "
                "Ensure .md or .txt files exist there.[/red]"
            )
            sys.exit(1)
        chunks = chunk_documents(documents)
        index, chunks = build_index(chunks)
        save_index(index, chunks)
        console.print("[green]✔[/green] Index built and saved.")

    return index, chunks


def answer_and_display(question: str, index, chunks):
    """Run the RAG pipeline and display the answer with Rich formatting."""
    with console.status("[bold cyan]Thinking…[/bold cyan]", spinner="dots"):
        try:
            result = generate_answer(question, index, chunks)
        except EnvironmentError as e:
            console.print(f"[red]Configuration error:[/red] {e}")
            return
        except Exception as e:
            console.print(f"[red]Error generating answer:[/red] {e}")
            return

    console.print()
    console.print(Rule("[bold cyan]Answer[/bold cyan]"))
    console.print(Markdown(result["answer"]))
    console.print()

    if result["sources"]:
        sources_str = ", ".join(f"[dim]{s}[/dim]" for s in sorted(result["sources"]))
        console.print(f"[bold]Sources:[/bold] {sources_str}")

    console.print(Rule(style="dim"))


def interactive_loop(index, chunks):
    """Run a REPL where the user can ask questions until they type 'exit'."""
    console.print(
        "\n[bold]Ask any accounting question.[/bold] "
        "Type [bold red]exit[/bold red] or [bold red]quit[/bold red] to stop.\n"
    )

    while True:
        try:
            question = Prompt.ask("[bold cyan]You[/bold cyan]").strip()
        except (KeyboardInterrupt, EOFError):
            console.print("\n[yellow]Goodbye![/yellow]")
            break

        if not question:
            continue

        if question.lower() in {"exit", "quit", "q", "bye"}:
            console.print("[yellow]Goodbye![/yellow]")
            break

        answer_and_display(question, index, chunks)


def main():
    parser = argparse.ArgumentParser(
        description="Hellobooks — AI-powered bookkeeping assistant"
    )
    parser.add_argument(
        "--rebuild",
        action="store_true",
        help="Force rebuild of the FAISS index from the knowledge base",
    )
    parser.add_argument(
        "--query",
        type=str,
        default=None,
        help="Ask a single question (non-interactive mode)",
    )
    args = parser.parse_args()

    # Validate API key early
    if not os.getenv("OPENROUTER_API_KEY"):
        console.print(
            "[red]Error:[/red] OPENROUTER_API_KEY is not set.\n"
            "Copy [bold].env.example[/bold] to [bold].env[/bold] and add your key."
        )
        sys.exit(1)

    print_banner()

    index, chunks = setup_index(force_rebuild=args.rebuild)

    if args.query:
        # Single-shot mode
        console.print(f"\n[bold]Question:[/bold] {args.query}\n")
        answer_and_display(args.query, index, chunks)
    else:
        # Interactive REPL mode
        interactive_loop(index, chunks)


if __name__ == "__main__":
    main()
