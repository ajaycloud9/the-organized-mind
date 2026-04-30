import json
import os

PROMPTS_DIR = os.path.join(os.path.dirname(__file__), "prompts")
PREFS_DIR = os.path.join(os.path.dirname(__file__), "preferences")


def load_prompt(filename: str) -> tuple[str, str]:
    """Load a prompt file. Returns (system_message, user_prompt).

    File format:
    ---
    SYSTEM: Your system message here
    ---
    The user prompt with {{variables}} here.
    """
    path = os.path.join(PROMPTS_DIR, filename)
    with open(path) as f:
        content = f.read()

    if content.startswith("---"):
        parts = content.split("---", 2)
        system_block = parts[1].strip()
        system = system_block.replace("SYSTEM:", "").strip()
        user_prompt = parts[2].strip()
    else:
        system = ""
        user_prompt = content.strip()

    return system, user_prompt


def fill_prompt(template: str, variables: dict) -> str:
    """Replace {{key}} placeholders with values from the variables dict."""
    result = template
    for key, value in variables.items():
        if isinstance(value, list):
            value = ", ".join(str(v) for v in value)
        elif isinstance(value, dict):
            value = json.dumps(value, indent=2)
        result = result.replace(f"{{{{{key}}}}}", str(value))
    return result


def load_preferences(person: str) -> dict:
    path = os.path.join(PREFS_DIR, f"{person}.json")
    with open(path) as f:
        return json.load(f)


def load_family_preferences() -> dict:
    path = os.path.join(PREFS_DIR, "family.json")
    with open(path) as f:
        return json.load(f)
