"""Synthesizer agent - synthesizes research notes and evaluates source credibility."""

import traceback
from langchain_core.prompts import ChatPromptTemplate
from loguru import logger

from src.config.llm import llm
from src.models.state import AgentState
from src.prompts.prompts import synthesizer_prompt
from src.utils.errors import retry_with_backoff


chain = ChatPromptTemplate.from_template(synthesizer_prompt) | llm


@retry_with_backoff(max_retries=3, base_delay=2.0, exceptions=(Exception,))
def _synthesize_notes(memory_context: str, research_notes: str, search_results: list) -> str:
    """Synthesize notes with retry logic."""
    logger.info("Synthesizing research notes")
    response = chain.invoke({
        "memory_context": memory_context,
        "research_notes": research_notes,
        "search_results": search_results,
    })
    return response.content


def synthesizer_agent(state: AgentState) -> AgentState:
    """Synthesize research notes and evaluate source credibility."""
    logger.info("=" * 50)
    logger.info("[Synthesizer] Agent Starting")
    logger.info("=" * 50)

    try:
        memory_context = state.get("memory_context", "")
        research_notes = state.get("research_notes", "")
        search_results = state.get("search_results", [])

        logger.info(f"Synthesizing {len(search_results)} search results")

        try:
            synthesized_notes = _synthesize_notes(
                memory_context=memory_context,
                research_notes=research_notes,
                search_results=search_results
            )
            state["synthesized_notes"] = synthesized_notes
            logger.info("Notes synthesized successfully")

        except Exception as e:
            logger.error(f"Failed to synthesize notes: {e}")
            logger.debug(traceback.format_exc())
            # Fallback to concatenating research notes
            state["synthesized_notes"] = research_notes or "Synthesis failed. Using raw research notes."
            logger.warning("Using fallback synthesized notes")

        logger.info("[Synthesizer] Agent Completed Successfully")
        return state

    except Exception as e:
        logger.error(f"[Synthesizer] Agent failed with unexpected error: {e}")
        logger.debug(traceback.format_exc())
        state["synthesized_notes"] = f"Agent error: {str(e)}"
        return state