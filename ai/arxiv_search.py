"""Fetch recent papers from arXiv API. Free, no API key required."""

import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET
from time import sleep

ARXIV_API = "http://export.arxiv.org/api/query"
NS = {"a": "http://www.w3.org/2005/Atom", "arxiv": "http://arxiv.org/schemas/atom"}


def search_arxiv(query: str, categories: list = None, max_results: int = 10) -> list:
    """Search arXiv for recent papers matching query and optional categories.

    Returns list of dicts: {id, title, authors, abstract, date, url, categories}
    """
    # Build search query: title match + optional category filter
    search_parts = [f'ti:"{query}"']
    if categories:
        cat_filter = " OR ".join(f"cat:{c}" for c in categories)
        search_parts.append(f"({cat_filter})")

    search_query = " AND ".join(search_parts)

    params = urllib.parse.urlencode({
        "search_query": search_query,
        "sortBy": "submittedDate",
        "sortOrder": "descending",
        "max_results": max_results,
    })

    url = f"{ARXIV_API}?{params}"

    try:
        with urllib.request.urlopen(url, timeout=15) as resp:
            xml_data = resp.read()
    except Exception:
        return []

    return _parse_feed(xml_data)


def fetch_papers_for_domain(domain_config: dict, max_results: int = 10) -> list:
    """Fetch papers for a domain config with multiple queries.

    domain_config: {"arxiv_categories": [...], "queries": [...]}
    Returns combined, deduplicated list of papers.
    """
    categories = domain_config.get("arxiv_categories", [])
    queries = domain_config.get("queries", [])
    seen_ids = set()
    results = []

    for query in queries:
        papers = search_arxiv(query, categories, max_results=max_results)
        for paper in papers:
            if paper["id"] not in seen_ids:
                seen_ids.add(paper["id"])
                results.append(paper)
        # arXiv requests 1 req per 3 seconds
        sleep(3)

    return results


def filter_unseen(papers: list, seen_ids: list) -> list:
    """Remove papers whose IDs are already in seen list."""
    seen_set = set(seen_ids)
    return [p for p in papers if p["id"] not in seen_set]


def _parse_feed(xml_data: bytes) -> list:
    """Parse arXiv Atom feed XML into list of paper dicts."""
    try:
        root = ET.fromstring(xml_data)
    except ET.ParseError:
        return []

    papers = []
    for entry in root.findall("a:entry", NS):
        paper_id = _extract_id(entry.find("a:id", NS).text)
        title = entry.find("a:title", NS).text.strip().replace("\n", " ")
        abstract = entry.find("a:summary", NS).text.strip().replace("\n", " ")
        published = entry.find("a:published", NS).text[:10]
        url = entry.find("a:id", NS).text

        authors = []
        for author in entry.findall("a:author", NS):
            name = author.find("a:name", NS)
            if name is not None:
                authors.append(name.text)

        categories = [c.get("term") for c in entry.findall("a:category", NS)]

        papers.append({
            "id": paper_id,
            "title": title,
            "authors": authors,
            "abstract": abstract,
            "date": published,
            "url": url,
            "categories": categories,
        })

    return papers


def _extract_id(arxiv_url: str) -> str:
    """Extract bare arXiv ID without version. e.g. '2604.26874' from 'http://arxiv.org/abs/2604.26874v1'"""
    # URL is like http://arxiv.org/abs/2604.26874v1 or http://arxiv.org/abs/quant-ph/0601050v3
    path = arxiv_url.rstrip("/")
    # Remove the base URL prefix
    if "/abs/" in path:
        raw_id = path.split("/abs/")[-1]
    else:
        raw_id = path.split("/")[-1]
    # Strip version suffix (v1, v2, etc.) — only from the last segment
    parts = raw_id.rsplit("/", 1)
    last = parts[-1]
    if "v" in last:
        last = last[:last.rfind("v")]
    parts[-1] = last
    return "/".join(parts)


def format_authors(authors: list, max_shown: int = 3) -> str:
    """Format author list: 'A, B, C et al.' or 'A, B'."""
    if not authors:
        return "Unknown"
    if len(authors) <= max_shown:
        return ", ".join(authors)
    return ", ".join(authors[:max_shown]) + " et al."
