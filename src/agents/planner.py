"""Planner agent - creates research plan before searching."""

import traceback
from langchain_core.prompts import ChatPromptTemplate
from loguru import logger

from src.prompts.prompts import planner_prompt
from src.config.llm import llm
from src.models.state import AgentState
from src.utils.errors import retry_with_backoff


planner_chain = (
    ChatPromptTemplate.from_template(planner_prompt)
    | llm
)


@retry_with_backoff(max_retries=3, base_delay=2.0, exceptions=(Exception,))
def _generate_plan(topic: str) -> str:
    """Generate research plan with retry logic."""
    logger.info(f"Generating research plan for topic: {topic}")
    response = planner_chain.invoke({"topic": topic})
    return response.content


def planner_agent(state: AgentState) -> AgentState:
    """Create a research plan before searching."""
    logger.info("=" * 50)
    logger.info("[Planner] Agent Starting")
    logger.info("=" * 50)

    try:
        topic = state["topic"]
        logger.info(f"Topic: {topic}")

        # Generate research plan with retry logic
        try:
            research_plan = _generate_plan(topic)
            state["research_plan"] = research_plan
            logger.info("Research plan generated successfully")

        except Exception as e:
            logger.error(f"Failed to generate research plan: {e}")
            logger.debug(traceback.format_exc())
            # Fallback to basic plan
            state["research_plan"] = f"1. Research {topic}\n2. Analyze findings\n3. Write report"
            logger.warning("Using fallback research plan")

        logger.info("[Planner] Agent Completed Successfully")
        return state

    except Exception as e:
        logger.error(f"[Planner] Agent failed with unexpected error: {e}")
        logger.debug(traceback.format_exc())
        state["research_plan"] = f"1. Research topic\n2. Analyze findings"
        return state