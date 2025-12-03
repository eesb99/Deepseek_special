"""
CLI interface for DeepSeek chatbot.

Main entry point providing interactive chat and other commands.
"""

import os
import sys
import uuid
import click
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.table import Table
from rich.spinner import Spinner
from rich.live import Live
from dotenv import load_dotenv
from openai import APITimeoutError

# Add parent directory to path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from src.models.registry import ModelRegistry
from src.storage.json_storage import JSONStorage
from src.conversation.manager import ConversationManager
from src.tools.question_generator import QuestionGenerator
from src.tools.proof_verifier import ProofVerifier
from src.tools.question_storage import QuestionStorage

# Load environment variables
load_dotenv()

# Initialize Rich console
console = Console()


@click.group()
def cli():
    """
    DeepSeek CLI Chatbot

    A production-quality CLI chatbot for DeepSeek API with
    extensible architecture and multi-turn conversations.
    """
    pass


@cli.command()
@click.option('--model', default='deepseek-speciale', help='Model to use')
@click.option('--load', help='Load existing conversation ID')
@click.option('--system', help='Custom system message')
def chat(model: str, load: str, system: str):
    """Start interactive chat mode."""

    try:
        # Initialize components
        registry = ModelRegistry("config/models.yaml")
        model_provider = registry.get(model)
        storage = JSONStorage("data/conversations")

        # Get system message
        if not system:
            import yaml
            with open("config/settings.yaml", 'r') as f:
                settings = yaml.safe_load(f)
                system = settings['cli']['system_message']

        # Create or load conversation
        manager = ConversationManager(
            model=model_provider,
            storage=storage,
            conversation_id=load if load else None,
            system_message=system
        )

        # Display welcome message
        _display_welcome(manager, model)

        # Main chat loop
        while True:
            try:
                user_input = console.input("\n[bold blue]You:[/bold blue] ")

                if not user_input.strip():
                    continue

                # Handle commands
                if user_input.startswith('/'):
                    if not _handle_command(user_input, manager):
                        break
                    continue

                # Send message and get response with progress indicator
                try:
                    with Live(
                        Spinner("dots", text="[cyan]Thinking...[/cyan]"),
                        console=console,
                        transient=True
                    ):
                        response = manager.send_message(user_input)

                    # Display response
                    console.print("\n[bold green]Assistant:[/bold green]")
                    console.print(Markdown(response))

                    # Show token usage
                    stats = manager.get_statistics()
                    console.print(
                        f"\n[dim]Tokens: {stats['total_tokens']} | "
                        f"Cost: ${stats['total_cost']:.4f}[/dim]"
                    )

                except APITimeoutError:
                    console.print(
                        "\n[bold red]⏱ Request Timeout[/bold red]\n"
                        "The request took too long to complete.\n"
                        "[yellow]Tips:[/yellow]\n"
                        "• Try asking a simpler question\n"
                        "• Break complex questions into smaller parts\n"
                        "• Increase timeout in config/models.yaml\n"
                    )
                    manager.save()  # Save conversation before continuing

            except KeyboardInterrupt:
                console.print("\n\n[yellow]Saving conversation...[/yellow]")
                manager.save()
                console.print("[green]Goodbye![/green]")
                break
            except Exception as e:
                console.print(f"\n[bold red]Error:[/bold red] {e}")
                console.print("[yellow]Conversation saved. Type /help for help.[/yellow]")

    except ValueError as e:
        console.print(f"[bold red]Configuration Error:[/bold red] {e}")
        sys.exit(1)
    except Exception as e:
        console.print(f"[bold red]Unexpected Error:[/bold red] {e}")
        sys.exit(1)


@cli.command()
def list():
    """List all saved conversations."""

    storage = JSONStorage("data/conversations")
    summaries = storage.list_summaries()

    if not summaries:
        console.print("[yellow]No saved conversations found.[/yellow]")
        return

    # Create table
    table = Table(title="Saved Conversations")
    table.add_column("ID", style="cyan")
    table.add_column("Model", style="green")
    table.add_column("Messages", justify="right")
    table.add_column("Tokens", justify="right")
    table.add_column("Cost", justify="right")
    table.add_column("Created", style="dim")

    for summary in summaries:
        table.add_row(
            summary["conversation_id"][:8],
            summary["model"],
            str(summary["message_count"]),
            str(summary["total_tokens"]),
            f"${summary['total_cost']:.4f}",
            summary["created_at"][:10] if summary["created_at"] else "N/A"
        )

    console.print(table)


@cli.command()
@click.argument('conversation_id')
@click.option('--format', type=click.Choice(['json', 'markdown']), default='markdown')
def export(conversation_id: str, format: str):
    """Export a conversation."""

    storage = JSONStorage("data/conversations")

    if not storage.exists(conversation_id):
        console.print(f"[red]Conversation '{conversation_id}' not found.[/red]")
        return

    # Load conversation
    data = storage.load(conversation_id)

    if format == 'json':
        import json
        output = json.dumps(data, indent=2)
        console.print(output)
    else:
        # Create temporary manager to use export_markdown
        registry = ModelRegistry("config/models.yaml")
        model_name = data.get("metadata", {}).get("model", "deepseek-speciale")
        model_provider = registry.get(model_name)

        manager = ConversationManager(
            model=model_provider,
            storage=storage,
            conversation_id=conversation_id
        )

        output = manager.export_markdown()
        console.print(Markdown(output))


def _display_welcome(manager: ConversationManager, model: str):
    """Display welcome message."""

    stats = manager.get_statistics()
    is_new = stats['message_count'] == 0

    welcome_text = f"""
# DeepSeek {model.upper()} - Ready

**Conversation ID:** `{manager.conversation_id[:8]}...`
**Status:** {'New conversation' if is_new else f"Resumed ({stats['message_count']} messages)"}
**Model:** {stats['model']}

**Commands:**
- `/exit` - Save and quit
- `/stats` - Show statistics
- `/clear` - Clear history
- `/help` - Show all commands

Type your message or a command to begin.
    """

    console.print(Panel(Markdown(welcome_text.strip()), border_style="green"))


def _handle_command(cmd: str, manager: ConversationManager) -> bool:
    """
    Handle CLI commands.

    Returns:
        bool: True to continue chat, False to exit
    """

    cmd = cmd.lower().strip()

    if cmd == '/exit' or cmd == '/quit':
        manager.save()
        console.print("\n[green]Conversation saved. Goodbye![/green]")
        return False

    elif cmd == '/stats':
        stats = manager.get_statistics()
        table = Table(title="Conversation Statistics")
        table.add_column("Metric", style="cyan")
        table.add_column("Value", style="green")

        table.add_row("ID", stats["conversation_id"][:16] + "...")
        table.add_row("Model", stats["model"])
        table.add_row("Messages", str(stats["message_count"]))
        table.add_row("Total Tokens", str(stats["total_tokens"]))
        table.add_row("Total Cost", f"${stats['total_cost']:.4f}")
        table.add_row("Created", stats["created_at"][:19] if stats["created_at"] else "N/A")

        console.print("\n")
        console.print(table)

    elif cmd == '/clear':
        manager.clear_history()
        console.print("\n[yellow]Conversation history cleared.[/yellow]")

    elif cmd == '/help':
        _show_help()

    elif cmd == '/save':
        manager.save()
        console.print(f"\n[green]Conversation saved: {manager.conversation_id}[/green]")

    else:
        console.print(f"\n[red]Unknown command: {cmd}[/red]")
        console.print("[dim]Type /help for available commands[/dim]")

    return True


def _show_help():
    """Display help information."""

    help_text = """
# Available Commands

- `/exit`, `/quit` - Save conversation and exit
- `/stats` - Show conversation statistics
- `/clear` - Clear conversation history (keeps system message)
- `/save` - Manually save conversation
- `/help` - Show this help message

# Tips

- Press `Ctrl+C` to exit (conversation will be saved)
- Use `--load <conversation-id>` to resume a previous conversation
- Use `--model <model-name>` to use a different model
- Conversations are auto-saved after each message

# Examples

```bash
# Start new chat
python -m src.cli.main chat

# Resume existing conversation
python -m src.cli.main chat --load abc123

# List all conversations
python -m src.cli.main list

# Export conversation
python -m src.cli.main export abc123 --format markdown
```
    """

    console.print(Panel(Markdown(help_text.strip()), border_style="blue"))


@cli.command()
@click.option('--difficulty',
              type=click.Choice(['easy', 'medium', 'hard', 'expert']),
              default='medium',
              help='Question difficulty level')
@click.option('--topic',
              help='Math topic (e.g., algebra, geometry, logic)')
@click.option('--age-range',
              help='Target age range (e.g., "10-12")')
@click.option('--type',
              help='Question type (word problem, puzzle, proof, etc.)')
@click.option('--constraints',
              help='Additional constraints or requirements')
@click.option('--save/--no-save',
              default=True,
              help='Save generated question to storage')
def generate_question(
    difficulty: str,
    topic: str,
    age_range: str,
    type: str,
    constraints: str,
    save: bool
):
    """Generate a math question with specified parameters."""

    try:
        # Initialize components
        registry = ModelRegistry("config/models.yaml")
        model_provider = registry.get("deepseek-speciale")
        generator = QuestionGenerator(model_provider)
        storage = QuestionStorage("data/questions")

        # Show generation progress
        with Live(
            Spinner("dots", text="[cyan]Generating question...[/cyan]"),
            console=console,
            transient=True
        ):
            result = generator.generate_question(
                difficulty=difficulty,
                topic=topic,
                age_range=age_range,
                question_type=type,
                constraints=constraints
            )

        # Display question in panel
        question_text = f"""
## Generated Question

**Difficulty:** {result['difficulty']}
**Topic:** {result.get('topic', 'General')}

{result['question']}
        """

        console.print(Panel(
            Markdown(question_text.strip()),
            title="Math Question",
            border_style="green"
        ))

        # Show metadata
        metadata = result['metadata']
        console.print(
            f"\n[dim]Tokens: {metadata['tokens']} | "
            f"Cost: ${metadata['cost']:.4f}[/dim]"
        )

        # Save if requested
        if save:
            question_id = str(uuid.uuid4())
            storage.save(question_id, result)
            console.print(
                f"\n[green]Question saved with ID: {question_id[:8]}...[/green]"
            )

    except ValueError as e:
        console.print(f"[bold red]Configuration Error:[/bold red] {e}")
        sys.exit(1)
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {e}")
        sys.exit(1)


@cli.command()
@click.argument('problem', required=True)
@click.option('--answer',
              help='Proposed answer to verify')
@click.option('--proof',
              help='Proposed proof to verify')
@click.option('--level',
              type=click.Choice(['basic', 'thorough', 'rigorous']),
              default='thorough',
              help='Verification thoroughness level')
def verify_proof(
    problem: str,
    answer: str,
    proof: str,
    level: str
):
    """Verify a mathematical problem, answer, or proof.

    PROBLEM is the problem statement to verify.
    """

    try:
        # Initialize components
        registry = ModelRegistry("config/models.yaml")
        model_provider = registry.get("deepseek-speciale")
        verifier = ProofVerifier(model_provider)

        # Show verification progress
        with Live(
            Spinner("dots", text="[cyan]Verifying...[/cyan]"),
            console=console,
            transient=True
        ):
            result = verifier.verify_proof(
                problem=problem,
                proposed_answer=answer,
                proposed_proof=proof,
                verification_level=level
            )

        # Display verification analysis
        console.print("\n[bold cyan]Verification Analysis:[/bold cyan]")
        console.print(Markdown(result['verification']))

        # Show metadata
        metadata = result['metadata']
        console.print(
            f"\n[dim]Tokens: {metadata['tokens']} | "
            f"Cost: ${metadata['cost']:.4f}[/dim]"
        )

    except ValueError as e:
        console.print(f"[bold red]Configuration Error:[/bold red] {e}")
        sys.exit(1)
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {e}")
        sys.exit(1)


@cli.command()
@click.option('--difficulty',
              type=click.Choice(['easy', 'medium', 'hard', 'expert']),
              help='Filter by difficulty level')
@click.option('--topic',
              help='Filter by topic')
@click.option('--limit',
              type=int,
              default=20,
              help='Maximum number of questions to display')
def list_questions(difficulty: str, topic: str, limit: int):
    """List previously generated math questions."""

    storage = QuestionStorage("data/questions")

    # Get filtered summaries
    if difficulty or topic:
        summaries = storage.filter_by(difficulty=difficulty, topic=topic)
    else:
        summaries = storage.list_summaries()

    if not summaries:
        console.print("[yellow]No questions found.[/yellow]")
        if difficulty or topic:
            console.print(f"[dim]Filters: difficulty={difficulty}, topic={topic}[/dim]")
        return

    # Limit results
    summaries = summaries[:limit]

    # Create table
    table = Table(title="Generated Math Questions")
    table.add_column("ID", style="cyan")
    table.add_column("Difficulty", style="green")
    table.add_column("Topic", style="blue")
    table.add_column("Tokens", justify="right")
    table.add_column("Cost", justify="right")
    table.add_column("Generated", style="dim")
    table.add_column("Preview", style="yellow")

    for summary in summaries:
        table.add_row(
            summary["question_id"][:8],
            summary.get("difficulty", "N/A"),
            summary.get("topic", "general")[:15],
            str(summary.get("tokens", 0)),
            f"${summary.get('cost', 0.0):.4f}",
            summary.get("generated_at", "")[:10],
            summary.get("question_preview", "")[:40]
        )

    console.print(table)

    # Show summary stats
    total_cost = sum(s.get("cost", 0.0) for s in summaries)
    total_tokens = sum(s.get("tokens", 0) for s in summaries)

    console.print(
        f"\n[dim]Showing {len(summaries)} questions | "
        f"Total tokens: {total_tokens} | "
        f"Total cost: ${total_cost:.4f}[/dim]"
    )


@cli.command()
@click.argument('question_id')
def view_question(question_id: str):
    """View a saved question by ID."""

    storage = QuestionStorage("data/questions")

    # Load question (support partial IDs)
    all_ids = storage.list_all()
    matching_ids = [qid for qid in all_ids if qid.startswith(question_id)]

    if not matching_ids:
        console.print(f"[red]Question '{question_id}' not found.[/red]")
        return

    if len(matching_ids) > 1:
        console.print(f"[yellow]Multiple questions match '{question_id}':[/yellow]")
        for qid in matching_ids[:5]:
            console.print(f"  • {qid[:16]}...")
        return

    full_id = matching_ids[0]
    data = storage.load(full_id)

    if not data:
        console.print(f"[red]Error loading question.[/red]")
        return

    # Display question
    question_text = f"""
## Question

**ID:** {full_id[:16]}...
**Difficulty:** {data.get('difficulty', 'N/A')}
**Topic:** {data.get('topic', 'General')}
**Generated:** {data.get('metadata', {}).get('generated_at', 'N/A')[:19]}

{data.get('question', 'No question text available.')}
    """

    console.print(Panel(
        Markdown(question_text.strip()),
        border_style="cyan"
    ))

    # Show metadata
    metadata = data.get('metadata', {})
    console.print(
        f"\n[dim]Model: {metadata.get('model', 'N/A')} | "
        f"Tokens: {metadata.get('tokens', 0)} | "
        f"Cost: ${metadata.get('cost', 0.0):.4f}[/dim]"
    )


if __name__ == '__main__':
    cli()
