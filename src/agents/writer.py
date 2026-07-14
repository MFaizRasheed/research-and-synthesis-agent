"""Writer agent - writes the report from synthesized notes."""

import traceback
from langchain_core.prompts import ChatPromptTemplate
from loguru import logger

from src.config.llm import llm
from src.models.state import AgentState
from src.prompts.prompts import writer_prompt
from src.utils.errors import retry_with_backoff


chain = ChatPromptTemplate.from_template(writer_prompt) | llm


@retry_with_backoff(max_retries=3, base_delay=2.0, exceptions=(Exception,))
def _write_report(notes: str) -> str:
    """Write report with retry logic."""
    logger.info("Writing draft report")
    response = chain.invoke({"notes": notes})
    return response.content


def writer_agent(state: AgentState) -> AgentState:
    """Write the report from synthesized notes."""
    logger.info("=" * 50)
    logger.info("[Writer] Agent Starting")
    logger.info("=" * 50)

    try:
        notes = state["synthesized_notes"]
        logger.info(f"Writing report from {len(notes)} characters of notes")

        try:
            draft_report = _write_report(notes)
            state["draft_report"] = draft_report
            logger.info("Draft report written successfully")

        except Exception as e:
            logger.error(f"Failed to write draft report: {e}")
            logger.debug(traceback.format_exc())
            # Fallback to basic report
            state["draft_report"] = f"# Report\n\n{notes}"
            logger.warning("Using fallback draft report")

        logger.info("[Writer] Agent Completed Successfully")
        return state

    except Exception as e:
        logger.error(f"[Writer] Agent failed with unexpected error: {e}")
        logger.debug(traceback.format_exc())
        state["draft_report"] = f"# Error\n\nFailed to generate report: {str(e)}"
        return state