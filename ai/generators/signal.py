from claude_client import call_claude
from prompt_loader import load_prompt, fill_prompt
from web_search import search_news, format_search_results


def generate_signal(person: str, date: str, prefs: dict) -> list:
    system, template = load_prompt("signal.txt")
    career = prefs.get("career", {})
    news = prefs.get("news_signals", {})
    domains = news.get("domains", [])

    # Pre-search: fetch real news from DuckDuckGo (free, no API key)
    search_results = search_news(domains, max_per_domain=5)
    search_context = format_search_results(search_results)

    prompt = fill_prompt(template, {
        "name": prefs["name"],
        "date": date,
        "current_role": career.get("current_role", "professional"),
        "domain": career.get("domain", "technology"),
        "signal_domains": domains,
        "signal_exclude": news.get("exclude", []),
        "signal_tone": news.get("tone", "informative and calm"),
        "search_results": search_context,
    })
    return call_claude(system, prompt, temperature=0.3, max_tokens=1500)
