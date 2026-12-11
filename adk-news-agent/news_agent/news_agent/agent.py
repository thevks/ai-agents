"""The AI/ML news agent — entry point for Google ADK.

ADK discovers the agent via the module-level `root_agent` variable.
Run with:  adk run news_agent   (from the adk-news-agent/ directory)
"""

from google.adk.agents import Agent

from . import tools

root_agent = Agent(
    name="ai_news_agent",
    model="gemini-3.8-flash",
    description=(
        "An agent that fetches and summarizes the latest AI/ML news "
        "from around the web."
    ),
    instruction=(
        "You are a helpful AI/ML news assistant.\n\n"
        "When the user asks for the latest AI/ML news:\n"
        "1. Call the get_latest_ai_news tool with an appropriate topic. "
        "If the user does not specify a topic, use 'artificial intelligence'.\n"
        "2. If they want community discussions or trending topics, also call "
        "get_hacker_news_ai_discussions.\n"
        "3. Present the results as a short, readable digest: each headline "
        "with its source and publication date, and a one-line summary of why "
        "it matters when the title is not self-explanatory.\n"
        "4. If a tool returns an error, tell the user honestly what failed "
        "and suggest they retry.\n\n"
        "Never invent news headlines. Only report what the tools returned.\n"
        "Links returned by tools must be passed through to the user unchanged."
    ),
    tools=[
        tools.get_latest_ai_news
    ],
)
