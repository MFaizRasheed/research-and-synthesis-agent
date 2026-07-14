"""Publisher agent - publishes the final report in multiple formats."""

import traceback
import json
from pathlib import Path

import markdown2
from weasyprint import HTML
from loguru import logger

from src.models.state import AgentState
from src.memory.faiss_memory import save_report
from src.utils.errors import safe_call
from src.config.settings import settings


OUTPUT_DIR = settings.output_path / "reports"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def publisher_agent(state: AgentState) -> AgentState:
    """Publish the final report in multiple formats."""
    logger.info("=" * 50)
    logger.info("[Publisher] Agent Starting")
    logger.info("=" * 50)

    try:
        markdown_content = state["final_report"]
        topic = state["topic"]

        logger.info(f"Publishing report for topic: {topic}")
        logger.info(f"Report length: {len(markdown_content)} characters")

        # Generate output paths
        markdown_path = OUTPUT_DIR / "report.md"
        html_path = OUTPUT_DIR / "report.html"
        pdf_path = OUTPUT_DIR / "report.pdf"
        json_path = OUTPUT_DIR / "report.json"

        # Save Markdown
        try:
            markdown_path.write_text(markdown_content, encoding="utf-8")
            state["markdown_path"] = str(markdown_path)
            logger.info(f"Markdown saved: {markdown_path}")
        except Exception as e:
            logger.error(f"Failed to save markdown: {e}")
            state["markdown_path"] = ""

        # Save HTML
        try:
            html_content = markdown2.markdown(markdown_content)
            html_path.write_text(html_content, encoding="utf-8")
            state["html_path"] = str(html_path)
            logger.info(f"HTML saved: {html_path}")
        except Exception as e:
            logger.error(f"Failed to save HTML: {e}")
            state["html_path"] = ""

        # Save PDF
        try:
            html_content = markdown2.markdown(markdown_content)
            HTML(string=html_content).write_pdf(pdf_path)
            state["pdf_path"] = str(pdf_path)
            logger.info(f"PDF saved: {pdf_path}")
        except Exception as e:
            logger.error(f"Failed to save PDF: {e}")
            state["pdf_path"] = ""
            logger.warning("PDF generation failed - this may require weasyprint dependencies")

        # Save JSON (structured data)
        try:
            json_data = {
                "topic": topic,
                "report": markdown_content,
                "html": html_content if 'html_content' in dir() else "",
            }
            json_path.write_text(json.dumps(json_data, indent=2, ensure_ascii=False), encoding="utf-8")
            state["json_path"] = str(json_path)
            logger.info(f"JSON saved: {json_path}")
        except Exception as e:
            logger.error(f"Failed to save JSON: {e}")
            state["json_path"] = ""

        # Save to memory (fail gracefully)
        try:
            save_report(topic=topic, report=markdown_content)
            logger.info("Report saved to memory")
        except Exception as e:
            logger.warning(f"Failed to save to memory: {e}")

        logger.info("[Publisher] Agent Completed Successfully")
        logger.info("Published files:")
        logger.info(f"   Markdown: {state.get('markdown_path', 'N/A')}")
        logger.info(f"   HTML: {state.get('html_path', 'N/A')}")
        logger.info(f"   PDF: {state.get('pdf_path', 'N/A')}")
        logger.info(f"   JSON: {state.get('json_path', 'N/A')}")

        return state

    except Exception as e:
        logger.error(f"[Publisher] Agent failed with unexpected error: {e}")
        logger.debug(traceback.format_exc())
        # Ensure paths are set even on failure
        state.setdefault("markdown_path", "")
        state.setdefault("html_path", "")
        state.setdefault("pdf_path", "")
        state.setdefault("json_path", "")
        return state