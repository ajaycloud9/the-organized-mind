#!/usr/bin/env python3
"""Print freshness of ai-data.json and data.json for 'make status'."""
import json
import os
import datetime
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AI_JSON = os.path.join(ROOT, "ai", "output", "ai-data.json")
DATA_JSON = os.path.join(ROOT, "dashboard", "data.json")


def age(path):
    delta = datetime.datetime.now() - datetime.datetime.fromtimestamp(os.path.getmtime(path))
    h, m = divmod(int(delta.total_seconds()), 3600)
    m = m // 60
    return f"{h}h {m}m ago"


if os.path.exists(AI_JSON):
    try:
        ts = json.load(open(AI_JSON)).get("generated_at", "?")
        print(f"  ai-data.json  : {ts}  ({age(AI_JSON)})")
    except Exception:
        print(f"  ai-data.json  : (unreadable)")
else:
    print("  ai-data.json  : missing")

if os.path.exists(DATA_JSON):
    print(f"  data.json     : {age(DATA_JSON)}")
else:
    print("  data.json     : missing")
