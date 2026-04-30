from claude_client import call_claude
from prompt_loader import load_prompt, fill_prompt


def generate_health(person: str, prefs: dict, steps: dict, weather: dict) -> dict:
    system, template = load_prompt("health.txt")
    health = prefs.get("health", {})

    # Format 7-day step history for the prompt
    history = steps.get("history", [])
    steps_7day_lines = "\n".join(
        f"- {entry.get('date', 'unknown')}: {entry.get('value', 0):,} steps"
        for entry in history
    ) or "(no history available)"

    prompt = fill_prompt(template, {
        "name": prefs["name"],
        "date": "",
        "location": prefs.get("location", "Campbell, CA"),
        "weather_temp_f": weather.get("temp_f", "?"),
        "weather_temp_c": weather.get("temp_c", "?"),
        "weather_desc": weather.get("desc", "unknown"),
        "steps_goal": health.get("steps_goal", 10000),
        "steps_today": f"{steps.get('today', 0):,}",
        "steps_7day": steps_7day_lines,
        "available_nearby": health.get("available_nearby", []),
        "exercise_prefs": health.get("exercise_preferences", []),
        "avoid": health.get("avoid", []) or "(none)",
        "available_time": health.get("typical_available_time", "morning"),
    })
    return call_claude(system, prompt, temperature=0.0, max_tokens=1000)
