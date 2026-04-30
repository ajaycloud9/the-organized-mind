"""Generator for weekly research paper recommendations from arXiv."""

from claude_client import call_claude
from prompt_loader import load_prompt, fill_prompt
from arxiv_search import fetch_papers_for_domain, filter_unseen, format_authors


def generate_papers(family_prefs: dict, seen_ids: list) -> list:
    """Generate 2 paper recommendations: 1 quantum + 1 AI.

    Returns list of 2 paper dicts with keys:
    title, authors, url, date, arxiv_id, domain, summary, why_read
    """
    research_config = family_prefs.get("research_papers", {})
    domains_config = research_config.get("domains", {})
    context = research_config.get("context", {})

    system, template = load_prompt("paper.txt")
    results = []

    for domain_key, reader_key in [("quantum", "quantum_reader"), ("ai", "ai_reader")]:
        domain_cfg = domains_config.get(domain_key, {})
        reader_context = context.get(reader_key, "a researcher")

        # Fetch candidate papers from arXiv
        candidates = fetch_papers_for_domain(domain_cfg, max_results=5)

        # Filter out already-seen papers
        candidates = filter_unseen(candidates, seen_ids)

        if not candidates:
            continue

        # Format papers block for prompt
        papers_block = _format_candidates(candidates)
        seen_block = "\n".join(f"- {sid}" for sid in seen_ids[-20:]) if seen_ids else "(none yet)"

        prompt = fill_prompt(template, {
            "domain": domain_key.capitalize(),
            "reader_context": reader_context,
            "papers_block": papers_block,
            "seen_papers": seen_block,
        })

        paper = call_claude(system, prompt, temperature=0.2, max_tokens=800)
        if paper:
            results.append(paper)

    return results


def _format_candidates(papers: list) -> str:
    """Format paper list as text block for prompt injection."""
    lines = []
    for i, p in enumerate(papers, 1):
        authors_str = format_authors(p["authors"])
        lines.append(f"{i}. Title: {p['title']}")
        lines.append(f"   Authors: {authors_str}")
        lines.append(f"   ID: {p['id']} | Date: {p['date']} | URL: {p['url']}")
        lines.append(f"   Abstract: {p['abstract'][:300]}")
        lines.append("")
    return "\n".join(lines)
