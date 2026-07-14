"""Researcher agent - searches the web for relevant articles."""

import traceback
from langchain_core.prompts import ChatPromptTemplate
from loguru import logger

from src.prompts.prompts import research_prompt
from src.config.llm import llm
from src.config.settings import settings
from src.models.state import AgentState
from src.tools.web_search import search_web
from src.tools.web_fetch import fetch_articles
from src.utils.errors import retry_with_backoff, SearchError


chain = ChatPromptTemplate.from_template(research_prompt) | llm


@retry_with_backoff(max_retries=3, base_delay=2.0, exceptions=(Exception,))
def _perform_search(query: str, max_results: int, provider: str) -> list:
    """Perform web search with retry logic."""
    logger.info(f"Searching for: {query} (provider: {provider})")
    results = search_web(query=query, max_results=max_results, provider=provider)
    if not results:
        raise SearchError(f"No search results found for query: {query}")
    return results


@retry_with_backoff(max_retries=2, base_delay=1.0, exceptions=(Exception,))
def _fetch_article_content(urls: list[str], max_articles: int) -> list:
    """Fetch article content with retry logic."""
    logger.info(f"Fetching full content from {len(urls)} URLs")
    return fetch_articles(urls, max_articles=max_articles)


@retry_with_backoff(max_retries=2, base_delay=3.0, exceptions=(Exception,))
def _generate_research_notes(topic: str, research_plan: str, memory_context: str) -> str:
    """Generate research notes using LLM with retry logic."""
    logger.info("Generating research notes with LLM")
    response = chain.invoke({
        "topic": topic,
        "research_plan": research_plan,
        "memory_context": memory_context,
    })
    return response.content


def researcher_agent(state: AgentState) -> AgentState:
    """Search the web for relevant articles based on the research plan."""
    logger.info("=" * 50)
    logger.info("[Researcher] Agent Starting")
    logger.info("=" * 50)

    try:
        topic = state["topic"]
        research_plan = state.get("research_plan", "")
        memory_context = state.get("memory_context", "")

        # Get search provider from state or use default
        search_provider = state.get("search_provider", settings.DEFAULT_SEARCH_PROVIDER)

        # Get fetch_full_content from state or use default
        fetch_full_content = state.get("fetch_full_content", False)

        # Perform web search
        try:
            search_results = _perform_search(
                query=topic,
                max_results=10,
                provider=search_provider
            )
            state["search_results"] = search_results
            logger.info(f"Found {len(search_results)} search results")

        except SearchError as e:
            logger.error(f"Search failed: {e}")
            state["search_results"] = []
            state["research_notes"] = f"Search failed: {str(e)}"
            return state
        except Exception as e:
            logger.error(f"Unexpected error during search: {e}")
            logger.debug(traceback.format_exc())
            state["search_results"] = []
            state["research_notes"] = f"Search error: {str(e)}"
            return state

        # Optionally fetch full article content
        if fetch_full_content:
            logger.info("Fetching full article content...")
            try:
                urls = [r["url"] for r in search_results if r.get("url")]
                fetched = _fetch_article_content(urls, max_articles=5)
                state["fetched_articles"] = [
                    {
                        "url": a.url,
                        "title": a.title,
                        "content": a.content,
                        "author": a.author,
                        "published_date": a.published_date,
                        "source": a.source,
                    }
                    for a in fetched
                ]
                logger.info(f"Fetched {len(fetched)} full articles")

            except Exception as e:
                logger.warning(f"Failed to fetch full article content: {e}")
                state["fetched_articles"] = []

        # Generate research notes using LLM
        try:
            research_notes = _generate_research_notes(
                topic=topic,
                research_plan=research_plan,
                memory_context=memory_context
            )
            state["research_notes"] = research_notes
            logger.info("Research notes generated successfully")

        except Exception as e:
            logger.error(f"Failed to generate research notes: {e}")
            logger.debug(traceback.format_exc())
            state["research_notes"] = f"Failed to generate notes: {str(e)}"

        logger.info("[Researcher] Agent Completed Successfully")
        return state

    except Exception as e:
        logger.error(f"[Researcher] Agent failed with unexpected error: {e}")
        logger.debug(traceback.format_exc())
        state["research_notes"] = f"Agent error: {str(e)}"
        return state