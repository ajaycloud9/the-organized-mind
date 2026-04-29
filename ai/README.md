# AI — Claude-Powered Recommendations

This folder contains Python scripts that use the [Anthropic Claude SDK](https://docs.anthropic.com/en/api/getting-started) to generate personalized recommendations and store them locally.

## How It Works

1. A script runs and reads `what-we-like/<topic>.json` to get everything already suggested
2. That list is injected into the prompt so Claude never repeats a recommendation
3. Claude responds with 3 new suggestions in JSON format
4. The new names are appended to `what-we-like/<topic>.json`

```
Run script → load seen list → send prompt → parse response → append to what-we-like/
```

## Folder Structure

```
ai/
├── scripts/              # One script per recommendation topic
│   ├── get_my_movies.py
│   ├── get_my_books.py
│   └── helper.py         # Shared Claude client + message helpers
├── what-we-like/         # Your personal collection + Claude's memory (same file)
│   ├── movies.json
│   └── books.json
├── .env                  # API keys (gitignored)
├── pyproject.toml        # UV project + dependencies
└── README.md
```

## Setup

```bash
# Install dependencies
uv sync

# Add your Anthropic API key to .env
echo "ANTHROPIC_API_KEY=sk-ant-..." >> .env
echo "MODEL=claude-opus-4-5" >> .env
```

## Running

```bash
uv run scripts/get_my_movies.py
uv run scripts/get_my_books.py
```

## Adding a New Topic

Copy `scripts/get_my_movies.py`, update the prompt in `build_prompt()`, and change the `*_FILE` constant to point to a new `what-we-like/<topic>.json`.
