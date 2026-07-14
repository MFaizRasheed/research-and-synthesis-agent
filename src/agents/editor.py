"""Editor agent - reviews and edits the draft report according to style guide."""

import traceback
from langchain_core.prompts import ChatPromptTemplate
from loguru import logger

from src.config.llm import llm
from src.config.settings import settings
from src.models.state import AgentState
from src.prompts.prompts import editor_prompt, editor_review_prompt
from src.utils.errors import retry_with_backoff


chain = ChatPromptTemplate.from_template(editor_prompt) | llm
review_chain = ChatPromptTemplate.from_template(editor_review_prompt) | llm


@retry_with_backoff(max_retries=3, base_delay=2.0, exceptions=(Exception,))
def _edit_report(report: str, style_guide: str) -> str:
    """Edit report with retry logic."""
    logger.info("Editing draft report")
    response = chain.invoke({
        "report": report,
        "style_guide": style_guide,
    })
    return response.content


@retry_with_backoff(max_retries=2, base_delay=2.0, exceptions=(Exception,))
def _incorporate_feedback(report: str, feedback: str, style_guide: str) -> str:
    """Incorporate human feedback with retry logic."""
    logger.info("Incorporating human feedback")
    response = review_chain.invoke({
        "report": report,
        "feedback": feedback,
        "style_guide": style_guide,
    })
    return response.content


def editor_agent(state: AgentState, human_feedback: str = None) -> AgentState:
    """Review and edit the draft report according to style guide."""
    logger.info("=" * 50)
    logger.info("[Editor] Agent Starting")
    logger.info("=" * 50)

    try:
        draft_report = state.get("draft_report", "")
        style_guide = state.get("style_guide") or settings.get_style_guide()

        logger.info(f"Editing report ({len(draft_report)} chars) with style: {style_guide[:50]}...")

        # First pass: edit the draft
        try:
            edited_report = _edit_report(draft_report, style_guide)
            state["edited_report"] = edited_report
            logger.info("Draft edited successfully")

        except Exception as e:
            logger.error(f"Failed to edit draft: {e}")
            logger.debug(traceback.format_exc())
            # Fallback to using draft as-is
            state["edited_report"] = draft_report
            logger.warning("Using unedited draft as fallback")

        # Check if human feedback is provided
        if human_feedback:
            logger.info("Incorporating human feedback...")
            try:
                final_report = _incorporate_feedback(
                    state["edited_report"],
                    human_feedback,
                    style_guide
                )
                state["final_report"] = final_report
                logger.info("Human feedback incorporated successfully")

            except Exception as e:
                logger.error(f"Failed to incorporate feedback: {e}")
                logger.debug(traceback.format_exc())
                state["final_report"] = state["edited_report"]
                logger.warning("Using edited report without feedback incorporation")
        else:
            state["final_report"] = state["edited_report"]

        logger.info("[Editor] Agent Completed Successfully")
        return state

    except Exception as e:
        logger.error(f"[Editor] Agent failed with unexpected error: {e}")
        logger.debug(traceback.format_exc())
        state["final_report"] = state.get("draft_report", "# Error\n\nFailed to edit report")
        return state