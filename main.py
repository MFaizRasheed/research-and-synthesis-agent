"""Main entry point for the research and synthesis agent."""

import sys
from loguru import logger

# Setup logging
logger.remove()
logger.add(
    sys.stderr,
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <level>{message}</level>",
    level="INFO"
)

from src.graph.workflow import workflow
from src.utils.validation import validate_workflow_input, validate_agent_state
from src.config.settings import settings


def main(topic: str = None, **kwargs):
    """
    Run the research and synthesis agent.

    Args:
        topic: Research topic (required)
        **kwargs: Optional parameters
            - style_guide: Style guide name (default, newsletter, academic)
            - fetch_full_content: Whether to fetch full article content
            - search_provider: Search provider (tavily, duckduckgo, serper)
    """
    # Use default topic if not provided
    if not topic:
        topic = "AI developments this week"
        logger.info(f"No topic provided, using default: {topic}")

    try:
        # Validate input
        logger.info("Validating input...")
        validated_state = validate_workflow_input(topic, **kwargs)
        logger.info(f"Topic: {validated_state['topic']}")
        logger.info(f"Style: {validated_state['style_guide']}")
        logger.info(f"Search Provider: {validated_state['search_provider']}")
        logger.info(f"Fetch Full Content: {validated_state['fetch_full_content']}")

        # Add empty fields for workflow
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

        # Validate state has required fields
        if not validate_agent_state(state):
            raise ValueError("Invalid agent state")

        # Run the workflow
        logger.info("=" * 50)
        logger.info("Starting Research & Synthesis Agent")
        logger.info("=" * 50)

        result = workflow.invoke(state)

        logger.info("=" * 50)
        logger.info("Agent Completed Successfully")
        logger.info("=" * 50)

        # Print output files
        print("\n" + "=" * 50)
        print("📄 OUTPUT FILES")
        print("=" * 50)

        print(f"\n📝 Markdown: {result.get('markdown_path', 'N/A')}")
        print(f"🌐 HTML: {result.get('html_path', 'N/A')}")
        print(f"📕 PDF: {result.get('pdf_path', 'N/A')}")
        print(f"📋 JSON: {result.get('json_path', 'N/A')}")

        return result

    except ValueError as e:
        logger.error(f"Validation error: {e}")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Agent failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Research & Synthesis Agent")
    parser.add_argument(
        "mode",
        nargs="?",
        default="run",
        choices=["run", "api", "cli", "web"],
        help="Mode to run: 'run' (direct), 'api' (FastAPI), 'cli' (Click), 'web' (Streamlit)",
    )
    parser.add_argument("--topic", "-t", help="Research topic")
    parser.add_argument(
        "--style", "-s", default="default",
        choices=["default", "newsletter", "academic"],
        help="Style guide"
    )
    parser.add_argument(
        "--provider", "-p", default="tavily",
        choices=["tavily", "duckduckgo", "serper"],
        help="Search provider"
    )
    parser.add_argument("--fetch", action="store_true", help="Fetch full article content")
    parser.add_argument("--port", type=int, default=8000, help="Port for API/Web server")

    args, unknown = parser.parse_known_args()

    if args.mode == "run":
        # Direct execution
        result = main(
            topic=args.topic or "AI developments this week",
            style_guide=args.style,
            fetch_full_content=args.fetch,
            search_provider=args.provider,
        )
    elif args.mode == "api":
        # Start FastAPI server
        import uvicorn
        uvicorn.run("src.api.main:app", host="0.0.0.0", port=args.port, reload=True)
    elif args.mode == "cli":
        # Start CLI with remaining arguments
        from src.cli.main import cli
        sys.argv = ["cli"] + unknown
        sys.exit(cli())
    elif args.mode == "web":
        # Start Streamlit
        import subprocess
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", "src/web/main.py",
            "--server.port", str(args.port)
        ])