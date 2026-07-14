"""Memory agent - retrieves relevant previous reports from FAISS."""

import traceback
from loguru import logger

from src.models.state import AgentState
from src.memory.faiss_memory import retrieve_reports
from src.utils.errors import safe_call


def memory_agent(state: AgentState) -> AgentState:
    """Retrieve relevant previous reports from memory."""
    logger.info("=" * 50)
    logger.info("[Memory] Agent Starting")
    logger.info("=" * 50)

    try:
        topic = state["topic"]
        logger.info(f"Retrieving memory context for topic: {topic}")

        # Try to retrieve relevant reports
        def _retrieve_memory():
            return retrieve_reports(query=topic)

        docs = safe_call(_retrieve_memory, default=[], log_errors=True)

        # Build memory context from retrieved documents
        memory_context = ""
        if docs:
            logger.info(f"Found {len(docs)} relevant reports from memory")
            for i, doc in enumerate(docs):
                memory_context += doc.page_content
                memory_context += "\n\n"
        else:
            logger.info("No previous reports found in memory")

        state["memory_context"] = memory_context
        logger.info("[Memory] Agent Completed Successfully")
        return state

    except Exception as e:
        logger.error(f"[Memory] Agent failed: {e}")
        logger.debug(traceback.format_exc())
        state["memory_context"] = ""
        return state