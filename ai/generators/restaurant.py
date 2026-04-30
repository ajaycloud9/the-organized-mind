from claude_client import call_claude
from prompt_loader import load_prompt, fill_prompt
from seen_lists import format_seen_block


def generate_restaurant(family_prefs: dict, seen: list) -> dict:
    system, template = load_prompt("restaurant.txt")
    ent = family_prefs.get("entertainment", {})
    restaurants = ent.get("restaurants", {})
    prompt = fill_prompt(template, {
        "date": "",
        "restaurant_area": restaurants.get("area", "Campbell / San Jose / South Bay, CA"),
        "restaurant_cuisines": restaurants.get("cuisines_liked", []),
        "restaurant_budget": restaurants.get("budget", "$$-$$$"),
        "restaurant_notes": restaurants.get("notes", ""),
        "seen_restaurants": format_seen_block(seen),
    })
    return call_claude(system, prompt, temperature=0.3, max_tokens=600)
