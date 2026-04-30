"""
Shared fixtures for the AI sync test suite.
All fixtures that return AI content use minimal valid dicts matching the
real schema — so schema tests catch regressions even with mocked Claude.
"""
import importlib.util
import json
import os
import sys
import pytest

# ---------------------------------------------------------------------------
# ai-sync.py has a hyphen so it can't be imported normally.
# Load it once at session start and register as 'ai_sync' in sys.modules.
# ---------------------------------------------------------------------------

def _load_ai_sync():
    if "ai_sync" not in sys.modules:
        ai_dir = os.path.join(os.path.dirname(__file__), "..")
        spec = importlib.util.spec_from_file_location(
            "ai_sync", os.path.join(ai_dir, "ai-sync.py")
        )
        mod = importlib.util.module_from_spec(spec)
        sys.modules["ai_sync"] = mod
        spec.loader.exec_module(mod)


_load_ai_sync()

# ---------------------------------------------------------------------------
# Preference fixtures (loaded from real files — catch malformed JSON early)
# ---------------------------------------------------------------------------

@pytest.fixture(scope="session")
def ajay_prefs():
    path = os.path.join(os.path.dirname(__file__), "..", "preferences", "ajay.json")
    with open(path) as f:
        return json.load(f)


@pytest.fixture(scope="session")
def archana_prefs():
    path = os.path.join(os.path.dirname(__file__), "..", "preferences", "archana.json")
    with open(path) as f:
        return json.load(f)


@pytest.fixture(scope="session")
def family_prefs():
    path = os.path.join(os.path.dirname(__file__), "..", "preferences", "family.json")
    with open(path) as f:
        return json.load(f)


# ---------------------------------------------------------------------------
# Reusable data stubs
# ---------------------------------------------------------------------------

@pytest.fixture()
def sample_weather():
    return {"temp_f": "68", "temp_c": "20", "desc": "Partly cloudy"}


@pytest.fixture()
def sample_steps():
    return {
        "today": 9933,
        "goal": 10000,
        "history": [
            {"date": "Apr 22", "value": 11200},
            {"date": "Apr 23", "value": 8400},
            {"date": "Apr 24", "value": 15300},
            {"date": "Apr 25", "value": 1978},
            {"date": "Apr 26", "value": 17286},
            {"date": "Apr 27", "value": 12100},
            {"date": "Apr 28", "value": 9933},
        ],
    }


# ---------------------------------------------------------------------------
# Minimal valid AI response fixtures (one per generator)
# ---------------------------------------------------------------------------

@pytest.fixture()
def quote_response():
    return {
        "quote": "The cure for boredom is curiosity.",
        "author": "Dorothy Parker",
        "author_context": "American wit · 1893–1967",
        "domain": "Creativity",
        "why_today": "Mid-week energy flatlines; curiosity sustains it.",
    }


@pytest.fixture()
def word_response():
    return {
        "word": "liminal",
        "part_of_speech": "adjective",
        "definition": "Relating to a transitional state.",
        "example_1": "She sat in the liminal space between sleep and waking.",
        "example_2": "The hallway felt liminal, leading nowhere and everywhere.",
        "synonyms": ["transitional", "threshold"],
        "antonyms": ["settled", "permanent"],
    }


@pytest.fixture()
def focus_response():
    return {
        "current_skills": ["Skill A", "Skill B"],
        "next_skills": ["Skill C", "Skill D"],
        "today_task": "Write one RFC comment this morning.",
        "today_task_context": "Staff engineers influence by reviewing others' designs.",
        "possibility_headline": "You could become Principal Engineer.",
        "possibility_sub": "Defining platform strategy for 50+ teams.",
    }


@pytest.fixture()
def health_response():
    return {
        "observation": "You're 67 steps from your goal.",
        "observation_sub": "Just a short walk to close it out.",
        "primary": {
            "name": "Quick Goal-Closer Walk",
            "type_label": "Neighborhood Walk",
            "type_category": "Outdoor",
            "duration": "5 min",
            "est_steps": "~500",
            "effort": "Low",
            "description": "Walk around the block.",
            "why_today": "You're literally 67 steps from goal.",
            "icon_emoji": "🚶",
        },
        "alternative": {
            "name": "Home Stretching",
            "type_label": "Active Recovery",
            "type_category": "Mind-body",
            "duration": "15 min",
            "est_steps": "~200",
            "effort": "Low",
            "description": "Leg swings and hip openers on your mat.",
            "why_today": "If rain keeps you in, this keeps momentum.",
            "icon_emoji": "🧘",
        },
    }


@pytest.fixture()
def signal_response():
    return [
        {
            "headline": "AI framework cuts training time by 40%",
            "source": "Nature Machine Intelligence",
            "url": "https://www.nature.com/articles/s42256-026-00123-4",
            "date": "2026-04-28",
            "summary": "New framework optimises ML training across heterogeneous networks.",
            "why_it_matters": "Relevant to platform infrastructure decisions.",
            "category": "ML Infrastructure",
            "domain_tag": "AI and machine learning",
        },
        {
            "headline": "India CDAC demos 400Gbps optical switching",
            "source": "The Hindu BusinessLine",
            "url": "https://www.thehindubusinessline.com/info-tech/cdac-400gbps-optical/article123.ece",
            "date": "2026-04-27",
            "summary": "Domestically developed optical circuit switching for data centres.",
            "why_it_matters": "Shapes procurement options for infra teams in the region.",
            "category": "Network Hardware",
            "domain_tag": "India tech sector",
        },
        {
            "headline": "Room-temperature quantum networking over 50km fiber",
            "source": "Science",
            "url": "https://www.science.org/doi/10.1126/science.abq1234",
            "date": "2026-04-25",
            "summary": "Diamond-based emitters enable quantum state transmission at room temp.",
            "why_it_matters": "Informs long-term infrastructure roadmap planning.",
            "category": "Quantum Networking",
            "domain_tag": "science breakthroughs",
        },
    ]


@pytest.fixture()
def movie_response():
    return {
        "title": "The Handmaiden",
        "year": "2016",
        "rating": "R",
        "runtime": "2h 25m",
        "director": "Park Chan-wook",
        "description": "A baroque puzzle box of desire and deception.",
        "why_this_week": "Pairs well with Parasite for dinner discussion.",
        "genres": ["Thriller", "Romance"],
        "streaming": "MUBI",
        "language": "Korean",
    }


@pytest.fixture()
def book_response():
    return {
        "title": "The Overstory",
        "author": "Richard Powers",
        "year": "2018",
        "genre_tags": ["Literary Fiction", "Philosophy"],
        "description": "Nine Americans discover that trees communicate across centuries.",
        "why_this_week": "Perfect for your Sunday afternoon reading session.",
        "pages": 512,
        "reading_time": "~12 hours",
    }


@pytest.fixture()
def restaurant_response():
    return {
        "name": "Dio Deka",
        "cuisine": "Greek",
        "price_range": "$$$",
        "rating": "4.6",
        "distance": "0.5 miles from Campbell",
        "must_order": ["Grilled Octopus", "Lamb Chops"],
        "vibe_tags": ["Date Night", "Intimate"],
        "description": "Upscale Greek dining in downtown Los Gatos.",
        "why_this_week": "You've been wanting a special-occasion dinner.",
        "reservation_tip": "Book 2 days ahead for weekend seating.",
    }


@pytest.fixture()
def paper_response():
    return {
        "title": "Semi-transmitter-device-independent quantum key distribution",
        "authors": "Qiang Zeng, Abhishek Mishra, Haoyang Wang et al.",
        "url": "http://arxiv.org/abs/2604.25225v2",
        "date": "2026-04-28",
        "arxiv_id": "2604.25225",
        "domain": "Quantum",
        "summary": "This paper proposes a QKD protocol that relaxes device-independence assumptions on the transmitter side while maintaining security.",
        "why_read": "Directly relevant to your entanglement-based QKD research — offers a new security model you could compare against your random grouping approach.",
    }
