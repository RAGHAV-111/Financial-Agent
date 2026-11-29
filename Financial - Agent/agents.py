"""Shared agent definitions for the financial assistant."""
import os
import re
import time

from dotenv import load_dotenv
from google.api_core.exceptions import ResourceExhausted
from phi.utils.log import logger
from phi.agent import Agent
from phi.model.groq import Groq
from phi.model.google import Gemini
from phi.model.openai import OpenAIChat
from phi.tools.duckduckgo import DuckDuckGo
from phi.tools.github import GithubTools
from phi.tools.yfinance import YFinanceTools

load_dotenv()

PROVIDER = os.getenv("LLM_PROVIDER", "groq").lower()
GEMINI_MAX_RETRIES = int(os.getenv("GEMINI_MAX_RETRIES", "6"))


def _retry_delay(err: Exception, attempt: int) -> float:
    """Seconds to wait after a 429: Google's suggested retry delay if present, else exponential backoff."""
    m = re.search(r"retry_delay\s*\{\s*seconds:\s*(\d+)", str(err)) or re.search(r"retry in ([\d.]+)s", str(err))
    return min(float(m.group(1)) + 1 if m else 5 * 2**attempt, 65)


class RetryingGemini(Gemini):
    """Gemini that waits and retries on 429 (free tier allows only ~15 requests/minute)."""

    def invoke(self, messages):
        for attempt in range(GEMINI_MAX_RETRIES + 1):
            try:
                return super().invoke(messages)
            except ResourceExhausted as e:
                if attempt == GEMINI_MAX_RETRIES:
                    raise
                delay = _retry_delay(e, attempt)
                logger.warning(f"Gemini rate limit hit; retrying in {delay:.0f}s ({attempt + 1}/{GEMINI_MAX_RETRIES})")
                time.sleep(delay)

    def invoke_stream(self, messages):
        for attempt in range(GEMINI_MAX_RETRIES + 1):
            started = False
            try:
                for chunk in super().invoke_stream(messages):
                    started = True
                    yield chunk
                return
            except ResourceExhausted as e:
                if started or attempt == GEMINI_MAX_RETRIES:  # can't safely retry mid-stream
                    raise
                delay = _retry_delay(e, attempt)
                logger.warning(f"Gemini rate limit hit; retrying in {delay:.0f}s ({attempt + 1}/{GEMINI_MAX_RETRIES})")
                time.sleep(delay)


def groq_model():
    """Model used by every agent. LLM_PROVIDER in .env: groq (default), openai or gemini."""
    if PROVIDER == "gemini":
        return RetryingGemini(id=os.getenv("GEMINI_MODEL", "gemini-flash-lite-latest"))
    if PROVIDER == "openai":
        return OpenAIChat(id=os.getenv("OPENAI_MODEL", "gpt-4o-mini"))
    return Groq(id=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"))


web_search_agent = Agent(
    name="Web Search Agent",
    role="Search the web for latest financial news and information",
    model=groq_model(),
    tools=[DuckDuckGo()],
    instructions=[
        "Always include sources in your response",
        "Focus on financial news and market analysis",
        "Provide recent and relevant information",
    ],
    show_tool_calls=True,
    markdown=True,
)

finance_agent = Agent(
    name="Finance AI Agent",
    role="Analyze stocks and provide financial recommendations",
    model=groq_model(),
    tools=[
        YFinanceTools(
            stock_price=True,
            analyst_recommendations=True,
            company_info=True,
            company_news=True,
            technical_indicators=True,
            stock_fundamentals=True,
        )
    ],
    instructions=[
        "Present data in organized tables",
        "Provide both technical and fundamental analysis",
        "Include risk factors in recommendations",
    ],
    show_tool_calls=True,
    markdown=True,
)

# GitHub agent: only enabled when GITHUB_ACCESS_TOKEN is set (GithubTools fails without it).
# Read-only by default; set GITHUB_ALLOW_WRITE=true to let it create issues/repos.
github_agent = None
if os.getenv("GITHUB_ACCESS_TOKEN"):
    allow_write = os.getenv("GITHUB_ALLOW_WRITE", "false").lower() == "true"
    github_agent = Agent(
        name="GitHub Agent",
        role="Research GitHub repositories, pull requests and open-source finance/trading projects",
        model=groq_model(),
        tools=[
            GithubTools(
                create_issue=allow_write,
                create_repository=allow_write,
            )
        ],
        instructions=[
            "Use your tools to answer questions about GitHub repositories",
            "Include repository links in your response",
            "Do not create any issues or repositories unless explicitly asked to do so",
        ],
        show_tool_calls=True,
        markdown=True,
    )

team = [web_search_agent, finance_agent] + ([github_agent] if github_agent else [])
all_agents = [a for a in (finance_agent, web_search_agent, github_agent) if a]

multi_agent = Agent(
    name="Financial Assistant",
    model=groq_model(),
    team=team,
    instructions=[
        "Combine web information with financial data",
        "Provide comprehensive analysis",
        "Present information in a clear, structured format",
        "Always include both technical and fundamental factors",
        "Always include sources",
    ],
    show_tool_calls=True,
    markdown=True,
)
