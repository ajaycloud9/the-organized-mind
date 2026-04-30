"""Free web search using DuckDuckGo (ddgs library). No API key required."""

from ddgs import DDGS


def search_news(domains: list, max_per_domain: int = 5) -> list:
    """Search DuckDuckGo News for each domain, return combined results.

    Returns list of dicts with keys: title, body, url, source, date.
    On failure (rate limit, network), returns empty list gracefully.
    """
    results = []
    try:
        with DDGS() as ddgs:
            for domain in domains[:3]:
                hits = ddgs.news(domain, max_results=max_per_domain)
                for h in hits:
                    results.append({
                        "title": h.get("title", ""),
                        "body": h.get("body", ""),
                        "url": h.get("url", ""),
                        "source": h.get("source", ""),
                        "date": h.get("date", ""),
                    })
    except Exception:
        # Network issues, rate limits — fail gracefully
        return []
    return results


def format_search_results(results: list) -> str:
    """Format search results as a text block for injection into a prompt."""
    if not results:
        return ""
    lines = []
    for i, r in enumerate(results, 1):
        lines.append(f"{i}. [{r['source']}] {r['title']}")
        lines.append(f"   {r['body']}")
        lines.append(f"   URL: {r['url']}")
        lines.append(f"   Date: {r['date']}")
        lines.append("")
    return "\n".join(lines)
