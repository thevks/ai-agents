# AI/ML News Agent — Google ADK

A basic AI agent built with **Google Agent Development Kit (ADK)** that fetches and summarizes the latest AI/ML news. Ask it things like *"what's the latest AI news?"* or *"any news about LLMs?"* and it calls real news tools, then presents a readable digest.

## How it works

```
User prompt ──► Gemini LLM (via ADK Agent) ──► picks a tool ──► live news source
                    │                                              │
                    └──────────── formatted digest ◄───────────────┘
```

The agent has two **tools** (plain Python functions that ADK auto-exposes to the LLM):

| Tool | Source | Notes |
|------|--------|-------|
| `get_latest_ai_news(topic, max_articles)` | Google News RSS | Search any topic — "generative AI", "machine learning", "OpenAI", … No API key needed. |
| `get_hacker_news_ai_discussions(max_stories)` | Hacker News API | AI-related stories currently trending in the tech community. |

The LLM decides which tool to call based on the function **name, type hints and docstring** — that's the core ADK pattern: you write ordinary functions, ADK generates the tool schema from them.

## Project structure

ADK requires a specific layout: an *agent project folder* (`news_agent/`) containing a Python package with **the same name**, and a module-level `root_agent` variable in `agent.py` that ADK discovers.

```
adk-news-agent/
├── README.md                  ← this file
├── requirements.txt
├── .venv/                     ← virtualenv (not committed)
└── news_agent/                ← agent project folder (arg to `adk run`)
    ├── .env                   ← GOOGLE_API_KEY goes here
    └── news_agent/            ← the Python package
        ├── __init__.py
        ├── agent.py           ← defines root_agent (Agent, model, instruction, tools)
        └── tools.py           ← the two news tools
```

## Steps to build this from scratch

These are the exact steps used to create this project — follow them to reproduce it.

### 1. Prerequisites

- **Python 3.9 – 3.13** (ADK does not support 3.14/3.15 yet — if your system Python is newer, install a supported one; `uv` below handles this automatically)
- [`uv`](https://docs.astral.sh/uv/) (recommended) or plain `python -m venv`
- A **Gemini API key** — free from [Google AI Studio](https://aistudio.google.com/apikey)

### 2. Create the project and virtualenv

```bash
mkdir adk-news-agent && cd adk-news-agent

# With uv (pins Python 3.12 even if system Python is newer):
uv venv --python 3.12 .venv
source .venv/bin/activate

# Without uv:
# python3.12 -m venv .venv && source .venv/bin/activate
```

### 3. Install ADK

```bash
uv pip install google-adk requests feedparser
# or: pip install google-adk requests feedparser
```

- `google-adk` — the Agent Development Kit (also installs the `adk` CLI)
- `requests` — HTTP calls to the news feeds
- `feedparser` — parses RSS

Verify: `adk --version` (this project used **2.16.1**).

### 4. Create the ADK layout

```bash
mkdir -p news_agent/news_agent
touch news_agent/news_agent/__init__.py
```

### 5. Write the tools — `news_agent/news_agent/tools.py`

Each tool is a normal function. ADK reads the signature + docstring to build the tool definition, so write docstrings as if explaining the tool to the LLM. Return a **dict** with a `status` field (ADK convention: `"success"` or `"error"` + `error_message`).

Key detail: send a browser-like `User-Agent` header — Google News RSS rejects bare script requests with `HTTP 429`.

See `tools.py` in this repo for the full implementation (~100 lines):
- `get_latest_ai_news` → fetches `https://news.google.com/rss/search?q=<topic>`, parses with feedparser, returns title/link/source/published per article.
- `get_hacker_news_ai_discussions` → fetches HN top stories, keeps ones whose title matches AI keywords, returns title/url/score/comments.

### 6. Define the agent — `news_agent/news_agent/agent.py`

```python
from google.adk.agents import Agent
from . import tools

root_agent = Agent(
    name="ai_news_agent",
    model="gemini-2.0-flash",
    description="An agent that fetches and summarizes the latest AI/ML news.",
    instruction=(
        "You are a helpful AI/ML news assistant. ..."   # when to call which tool,
    ),                                                    # how to present results,
    tools=[                                               # and: never invent headlines
        tools.get_latest_ai_news,
        tools.get_hacker_news_ai_discussions,
    ],
)
```

The `instruction` is the agent's system prompt — it tells the model when to call each tool and how to format the answer (headline, source, date, one-line "why it matters"). `root_agent` must be module-level: that's how ADK finds it.

### 7. Configure the API key — `news_agent/.env`

ADK automatically loads `.env` from inside the agent project folder:

```bash
echo 'GOOGLE_API_KEY=your-real-key-here' > news_agent/.env
```

(Get the key at https://aistudio.google.com/apikey. In this repo the file exists with a placeholder — paste your key into it.)

### 8. Run it

```bash
# Terminal chat session (from adk-news-agent/):
adk run news_agent

# Or a browser UI (chat + event trace, at http://localhost:8000):
adk web
```

Example session:

```
user: what's the latest in AI?

ai_news_agent: Here's today's AI digest:

1. Designing deep-learning models that require less memory and power when
   deployed — MIT News
   Why it matters: efficiency gains make AI viable on edge devices.
2. Unlocking a decade of data from fusion energy experiments with machine
   learning — Phys.org
...
```

Try also: *"any news about OpenAI?"*, *"what are LLMs in the news for?"*, *"what's trending on Hacker News in AI?"*, *"give me 8 headlines about generative AI"*.

## What was verified

- Both tools tested live: Google News RSS returns current articles; the HN tool returns currently trending AI stories (an extra `User-Agent` header was required to avoid `429`).
- `agent.py` imports cleanly and the ADK `Agent` loads with both tools attached.
- `adk run` itself needs a valid `GOOGLE_API_KEY` in `news_agent/.env` (paste yours, then run).

## Ideas to extend

- **More sources**: add tools for arXiv (new ML papers), Reddit r/MachineLearning, or NewsAPI.
- **Google Search grounding**: swap the RSS tool for ADK's built-in `google_search` tool for broader coverage.
- **Multi-agent**: turn "news fetcher" and "digest writer" into sub-agents orchestrated by a coordinator.
- **Scheduling**: wrap `Runner` in a cron/script for a daily emailed digest (see ADK docs on the `Runner` + `SessionService` API for programmatic, non-CLI use).
- **Deployment**: `adk deploy` supports Cloud Run, Agent Engine, etc.

## References

- Google ADK docs: https://google.github.io/adk-docs/
- ADK quickstart: https://google.github.io/adk-docs/get-started/quickstart/
- Gemini API keys: https://aistudio.google.com/apikey
