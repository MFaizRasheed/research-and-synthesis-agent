"""Web fetching tools to get full article content."""

import requests
from typing import Optional
from dataclasses import dataclass
from concurrent.futures import ThreadPoolExecutor, as_completed
from bs4 import BeautifulSoup
from loguru import logger


@dataclass
class FetchedArticle:
    """Article content with metadata."""
    url: str
    title: str
    content: str
    author: Optional[str] = None
    published_date: Optional[str] = None
    source: Optional[str] = None


def fetch_article(url: str, timeout: int = 30) -> FetchedArticle:
    """
    Fetch full article content from a URL.

    Args:
        url: Article URL
        timeout: Request timeout in seconds

    Returns:
        FetchedArticle with extracted content
    """
    try:
        logger.debug(f"Fetching: {url}")
        response = requests.get(url, timeout=timeout, headers={
            "User-Agent": "Mozilla/5.0 (compatible; ResearchBot/1.0)"
        })
        response.raise_for_status()

        soup = BeautifulSoup(response.content, "html.parser")

        # Remove script and style elements
        for script in soup(["script", "style", "nav", "footer", "header"]):
            script.decompose()

        # Try to find the main content
        article = soup.find("article") or soup.find("main") or soup.find("div", class_=lambda x: x and "content" in x)

        if article:
            content = article.get_text(separator="\n", strip=True)
        else:
            # Fallback to body
            body = soup.find("body")
            content = body.get_text(separator="\n", strip=True) if body else ""

        # Extract metadata
        title = soup.find("title")
        title = title.get_text(strip=True) if title else ""

        # Try to find author
        author = None
        author_tag = soup.find("meta", attrs={"name": "author"}) or soup.find("span", class_=lambda x: x and "author" in x)
        if author_tag:
            author = author_tag.get("content", "") or author_tag.get_text(strip=True)

        # Try to find published date
        published_date = None
        date_tag = soup.find("meta", attrs={"name": "published"}) or soup.find("time")
        if date_tag:
            published_date = date_tag.get("content", "") or date_tag.get("datetime", "") or date_tag.get_text(strip=True)

        return FetchedArticle(
            url=url,
            title=title,
            content=content[:10000],  # Limit content length
            author=author,
            published_date=published_date,
            source=url.split("/")[2] if "://" in url else url
        )

    except requests.Timeout:
        logger.warning(f"Timeout fetching {url}")
        return FetchedArticle(
            url=url,
            title="",
            content=f"Error: Timeout while fetching article",
            source=url.split("/")[2] if "://" in url else url
        )
    except requests.HTTPError as e:
        logger.warning(f"HTTP error fetching {url}: {e}")
        status_code = e.response.status_code if e.response else "Unknown"
        return FetchedArticle(
            url=url,
            title="",
            content=f"Error: HTTP {status_code} while fetching article",
            source=url.split("/")[2] if "://" in url else url
        )
    except Exception as e:
        logger.warning(f"Error fetching {url}: {e}")
        return FetchedArticle(
            url=url,
            title="",
            content=f"Error fetching article: {str(e)}",
            source=url.split("/")[2] if "://" in url else url
        )


def fetch_articles(urls: list[str], max_articles: int = 5) -> list[FetchedArticle]:
    """
    Fetch multiple articles in parallel.

    Args:
        urls: List of article URLs
        max_articles: Maximum number of articles to fetch

    Returns:
        List of FetchedArticle objects
    """
    articles = []
    urls_to_fetch = urls[:max_articles]

    logger.info(f"Fetching {len(urls_to_fetch)} articles...")

    # Fetch sequentially to avoid overwhelming servers
    for url in urls_to_fetch:
        article = fetch_article(url)
        articles.append(article)

    logger.info(f"Successfully fetched {len(articles)} articles")
    return articles


def search_and_fetch(query: str, max_results: int = 5) -> list[FetchedArticle]:
    """
    Search for articles and fetch their full content.

    Args:
        query: Search query
        max_results: Maximum number of articles to fetch

    Returns:
        List of FetchedArticle objects with full content
    """
    from src.tools.web_search import search_web

    # First search
    logger.info(f"Searching and fetching for: {query}")
    results = search_web(query, max_results=max_results)

    if not results:
        logger.warning(f"No search results for: {query}")
        return []

    # Extract URLs
    urls = [r["url"] for r in results if r.get("url")]

    # Then fetch content
    return fetch_articles(urls, max_articles=max_results)