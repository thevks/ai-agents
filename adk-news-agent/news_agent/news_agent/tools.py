"""Tools for the AI/ML news agent.

Each tool is a plain Python function. Google ADK inspects the function
signature, type hints and docstring to auto-generate the tool schema that
the LLM uses to decide when and how to call it.
"""

import feedparser
import requests

# Free RSS sources — no API key required.
GOOGLE_NEWS_RSS = "https://news.google.com/rss/search?q={query}&hl=en-US&gl=US&ceid=US:en"
HACKER_NEWS_API = "https://hacker-news.firebaseio.com/v0/topstories.json"
HN_ITEM_API = "https://hacker-news.firebaseio.com/v0/item/{id}.json"

REQUEST_TIMEOUT = 10  # seconds

# Some feeds reject requests without a browser-like User-Agent (HTTP 429).
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
    )
}


def get_latest_ai_news(topic: str = "artificial intelligence", max_articles: int = 5) -> dict:
    """Fetches the latest AI/ML news headlines.

    Args:
        topic: The news topic to search for, e.g. "artificial intelligence",
            "machine learning", "LLM", "generative AI", or a company name
            like "OpenAI".
        max_articles: Maximum number of articles to return (1-10).

    Returns:
        A dict with the topic, source and a list of articles, each with
        title, link, source and published date.
    """
    max_articles = max(1, min(int(max_articles), 10))

    try:
        response = requests.get(
            GOOGLE_NEWS_RSS.format(query=requests.utils.quote(topic)),
            headers=HEADERS,
            timeout=REQUEST_TIMEOUT,
        )
        response.raise_for_status()
    except requests.RequestException as exc:
        return {"status": "error", "error_message": f"Failed to fetch news feed: {exc}"}

    feed = feedparser.parse(response.content)
    articles = [
        {
            "title": entry.get("title", ""),
            "link": entry.get("link", ""),
            "source": entry.get("source", {}).get("title", "Unknown"),
            "published": entry.get("published", "Unknown"),
        }
        for entry in feed.entries[:max_articles]
    ]

    if not articles:
        return {"status": "error", "error_message": f"No articles found for topic: {topic}"}

    return {
        "status": "success",
        "topic": topic,
        "source": "Google News RSS",
        "article_count": len(articles),
        "articles": articles,
    }
