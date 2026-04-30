import json
import urllib.request


def fetch_weather(city: str = "Campbell+CA") -> dict:
    """Fetch current weather from wttr.in. Returns safe defaults on failure."""
    try:
        url = f"https://wttr.in/{city}?format=j1"
        req = urllib.request.Request(url, headers={"User-Agent": "curl/7.68.0"})
        data = json.loads(urllib.request.urlopen(req, timeout=10).read())
        c = data["current_condition"][0]
        return {
            "temp_f": c["temp_F"],
            "temp_c": c["temp_C"],
            "desc": c["weatherDesc"][0]["value"],
        }
    except Exception as e:
        print(f"Weather fetch failed: {e}")
        return {"temp_f": "?", "temp_c": "?", "desc": "unknown"}
