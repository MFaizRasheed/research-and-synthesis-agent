"""CLI interface for the Research & Synthesis Agent."""

import sys
import os
from pathlib import Path
from typing import Optional

import click
from rich.console import Console
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.panel import Panel
from rich.markdown import Markdown

from src.graph.workflow import workflow
from src.utils.validation import validate_workflow_input
from src.config.settings import settings


console = Console()


@click.group()
@click.version_option(version="0.1.0")
def cli():
    """Research & Synthesis Agent - Multi-agent pipeline for research and report generation."""
    pass


@cli.command()
@click.argument("topic", required=False)
@click.option(
    "--style",
    "-s",
    "style_guide",
    type=click.Choice(["default", "newsletter", "academic"], case_sensitive=False),
    default="default",
    help="Style guide for the report",
)
@click.option(
    "--fetch/--no-fetch",
    "fetch_full_content",
    default=False,
    help="Fetch full article content",
)
@click.option(
    "--provider",
    "-p",
    "search_provider",
    type=click.Choice(["tavily", "duckduckgo", "serper"], case_sensitive=False),
    default="tavily",
    help="Search provider",
)
@click.option(
    "--output",
    "-o",
    "output_folder",
    type=click.Path(),
    default=None,
    help="Output folder for generated files",
)
@click.option(
    "--quiet",
    "-q",
    is_flag=True,
    help="Suppress verbose output",
)
def run(
    topic: Optional[str],
    style_guide: str,
    fetch_full_content: bool,
    search_provider: str,
    output_folder: Optional[str],
    quiet: bool,
):
    """Run a research task and generate a report.

    TOPIC: The research topic (optional, will prompt if not provided)
    """
    if not topic:
        topic = click.prompt("Enter research topic", type=str)
        if not topic:
            console.print("[red]Error: Topic cannot be empty[/red]")
            sys.exit(1)

    try:
        if not quiet:
            console.print(Panel(f"[bold cyan]Research & Synthesis Agent[/bold cyan]\n\nTopic: {topic}\nStyle: {style_guide}\nProvider: {search_provider}\nFetch Content: {fetch_full_content}"))

        # Validate input
        validated_state = validate_workflow_input(
            topic,
            style_guide=style_guide,
            fetch_full_content=fetch_full_content,
            search_provider=search_provider,
        )

        # Build initial state
        state = {
            **validated_state,
            "research_plan": "",
            "search_results": [],
            "fetched_articles": [],
            "research_notes": "",
            "synthesized_notes": "",
            "draft_report": "",
            "edited_report": "",
            "final_report": "",
            "markdown_path": "",
            "html_path": "",
            "pdf_path": "",
            "json_path": "",
            "memory_context": "",
        }

        # Run workflow
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            # Add tasks for each stage
            tasks = [
                "Loading memory context",
                "Creating research plan",
                "Searching web",
                "Synthesizing research",
                "Writing report",
                "Editing report",
                "Publishing output",
            ]

            main_task = progress.add_task("[cyan]Running research pipeline...", total=len(tasks))

            # Execute workflow
            result = workflow.invoke(state)

            progress.update(main_task, completed=len(tasks))

        # Display results
        console.print("\n[bold green]✓ Research completed successfully![/bold green]\n")

        # Create table of output files
        table = Table(title="Output Files", show_header=True, header_style="bold magenta")
        table.add_column("Format", style="cyan")
        table.add_column("Path", style="green")

        if result.get("markdown_path"):
            table.add_row("Markdown", result.get("markdown_path", "N/A"))
        if result.get("html_path"):
            table.add_row("HTML", result.get("html_path", "N/A"))
        if result.get("pdf_path"):
            table.add_row("PDF", result.get("pdf_path", "N/A"))
        if result.get("json_path"):
            table.add_row("JSON", result.get("json_path", "N/A"))

        console.print(table)

        # Show final report preview
        if result.get("final_report") and not quiet:
            console.print("\n[bold]Report Preview:[/bold]")
            preview = result["final_report"][:500] + "..." if len(result["final_report"]) > 500 else result["final_report"]
            console.print(Panel(preview, title="Final Report"))

    except ValueError as e:
        console.print(f"[red]Validation error: {e}[/red]")
        sys.exit(1)
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        sys.exit(1)


@cli.command()
def styles():
    """List available style guides."""
    table = Table(title="Available Style Guides", show_header=True, header_style="bold magenta")
    table.add_column("Name", style="cyan")
    table.add_column("Description", style="green")

    table.add_row("default", "Professional, informative, 800-1500 words")
    table.add_row("newsletter", "Casual, engaging, 1000-2000 words")
    table.add_row("academic", "Formal, analytical, 2000-4000 words")

    console.print(table)


@cli.command()
def providers():
    """List available search providers."""
    table = Table(title="Available Search Providers", show_header=True, header_style="bold magenta")
    table.add_column("Name", style="cyan")
    table.add_column("Status", style="green")
    table.add_column("Requires API Key", style="yellow")

    providers = [
        ("tavily", "Available" if settings.is_provider_available("tavily") else "Not configured", "Yes"),
        ("duckduckgo", "Available", "No"),
        ("serper", "Available" if settings.is_provider_available("serper") else "Not configured", "Yes"),
    ]

    for name, status, requires_key in providers:
        table.add_row(name, status, requires_key)

    console.print(table)


@cli.command()
@click.option(
    "--output",
    "-o",
    "output_folder",
    type=click.Path(exists=True),
    default=None,
    help="Output folder to list files from",
)
@click.option(
    "--limit",
    "-l",
    type=int,
    default=10,
    help="Maximum number of files to show",
)
def history(output_folder: Optional[str], limit: int):
    """List previously generated reports."""
    folder = Path(output_folder) if output_folder else settings.output_path

    if not folder.exists():
        console.print(f"[yellow]Output folder not found: {folder}[/yellow]")
        return

    # Find all report files
    reports = []
    for ext in ["*.md", "*.html", "*.pdf", "*.json"]:
        reports.extend(folder.glob(ext))

    # Sort by modification time (newest first)
    reports.sort(key=lambda x: x.stat().st_mtime, reverse=True)

    if not reports:
        console.print("[yellow]No reports found[/yellow]")
        return

    # Limit results
    reports = reports[:limit]

    table = Table(title=f"Recent Reports (from {folder})", show_header=True, header_style="bold magenta")
    table.add_column("File", style="cyan")
    table.add_column("Type", style="green")
    table.add_column("Modified", style="yellow")

    from datetime import datetime

    for report in reports:
        modified = datetime.fromtimestamp(report.stat().st_mtime)
        table.add_row(report.name, report.suffix[1:], modified.strftime("%Y-%m-%d %H:%M"))

    console.print(table)


@cli.command()
@click.argument("file_path", type=click.Path(exists=True))
def view(file_path: str):
    """View a generated report."""
    path = Path(file_path)

    if not path.exists():
        console.print(f"[red]File not found: {file_path}[/red]")
        sys.exit(1)

    suffix = path.suffix.lower()

    if suffix == ".md":
        # Render markdown
        content = path.read_text(encoding="utf-8")
        md = Markdown(content)
        console.print(md)
    elif suffix == ".json":
        # Pretty print JSON
        import json
        content = path.read_text(encoding="utf-8")
        data = json.loads(content)
        console.print_json(json.dumps(data, indent=2))
    elif suffix in [".html", ".pdf"]:
        console.print(f"[cyan]Cannot display {suffix} files directly.[/cyan]")
        console.print(f"File location: {path.absolute()}")
    else:
        console.print(f"[yellow]Unknown file type: {suffix}[/yellow]")


@cli.command()
def info():
    """Show agent configuration and status."""
    table = Table(title="Configuration", show_header=True, header_style="bold magenta")
    table.add_column("Setting", style="cyan")
    table.add_column("Value", style="green")

    table.add_row("Model", settings.OLLAMA_MODEL)
    table.add_row("Base URL", settings.OLLAMA_BASE_URL)
    table.add_row("Output Folder", str(settings.output_path))
    table.add_row("Default Style", settings.DEFAULT_STYLE)
    table.add_row("Default Provider", settings.DEFAULT_SEARCH_PROVIDER)

    console.print(table)


# Entry point
if __name__ == "__main__":
    cli()