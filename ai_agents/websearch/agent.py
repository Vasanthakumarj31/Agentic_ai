import os
import requests
import xml.etree.ElementTree as ET
from dotenv import load_dotenv

from google.adk.agents import LlmAgent
from google.adk.tools.function_tool import FunctionTool
from google.adk.models.lite_llm import LiteLlm
from google.genai.types import GenerateContentConfig, ThinkingConfig

load_dotenv()

# Load API Key
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

if not OPENROUTER_API_KEY:
    raise ValueError("OPENROUTER_API_KEY is not set")

os.environ["OPENROUTER_API_KEY"] = OPENROUTER_API_KEY

# FIXED MODEL NAME
MODEL = LiteLlm(
    model="openrouter/qwen/qwen-2.5-72b-instruct",
    api_key=OPENROUTER_API_KEY,
    max_tokens=150,
)

CONCISE = (
    "IMPORTANT: Your entire response must be concise, structured, and easy to read. "
    "Use bullet points for summarizing news articles. "
    "Do not pad or continue after the answer. "
    "Do NOT show your thinking or reasoning. Only output the final structured response."
)

# Disable thinking/reasoning output
NO_THINKING = GenerateContentConfig(
    thinking_config=ThinkingConfig(thinking_budget=0)
)


def fetch_latest_news(query: str) -> str:
    """
    Fetches latest news from Google News RSS.
    """

    try:
        query_encoded = requests.utils.quote(query)

        url = (
            f"https://news.google.com/rss/search?"
            f"q={query_encoded}&hl=en-US&gl=US&ceid=US:en"
        )

        response = requests.get(url, timeout=10)
        response.raise_for_status()

        root = ET.fromstring(response.text)

        items = root.findall(".//item")[:5]

        if not items:
            return f"No news found for '{query}'."

        news_list = []

        for item in items:
            title = item.find("title")
            pubDate = item.find("pubDate")

            title_text = title.text if title is not None else "No Title"
            date_text = pubDate.text if pubDate is not None else "Unknown Date"

            news_list.append(
                f"- {title_text}\n  Published: {date_text}"
            )

        return "\n\n".join(news_list)

    except Exception as e:
        return f"Error fetching news: {str(e)}"


# Tool
news_search_tool = FunctionTool(fetch_latest_news)


# =========================
# TECH + AI AGENT
# =========================
tech_ai_agent = LlmAgent(
    name="tech_ai_agent",
    model=MODEL,
    instruction=(
        "You are a Technology and AI News Agent. "
        "Use fetch_latest_news tool for AI and tech queries. "
        + CONCISE
    ),
    tools=[news_search_tool],
    generate_content_config=NO_THINKING,
)


# =========================
# SPORTS AGENT
# =========================
sports_agent = LlmAgent(
    name="sports_agent",
    model=MODEL,
    instruction=(
        "You are a Sports News Agent. "
        "Use fetch_latest_news tool for sports queries. "
        + CONCISE
    ),
    tools=[news_search_tool],
    generate_content_config=NO_THINKING,
)


# =========================
# FINANCE AGENT
# =========================
finance_agent = LlmAgent(
    name="finance_agent",
    model=MODEL,
    instruction=(
        "You are a Finance and Markets News Agent. "
        "Use fetch_latest_news tool for finance queries. "
        + CONCISE
    ),
    tools=[news_search_tool],
    generate_content_config=NO_THINKING,
)


# =========================
# POLITICS AGENT
# =========================
politics_agent = LlmAgent(
    name="politics_agent",
    model=MODEL,
    instruction=(
        "You are a Politics News Agent. "
        "Use fetch_latest_news tool for politics queries. "
        + CONCISE
    ),
    tools=[news_search_tool],
    generate_content_config=NO_THINKING,
)


# =========================
# HEALTH AGENT
# =========================
health_agent = LlmAgent(
    name="health_agent",
    model=MODEL,
    instruction=(
        "You are a Health and Science News Agent. "
        "Use fetch_latest_news tool for health and science queries. "
        + CONCISE
    ),
    tools=[news_search_tool],
    generate_content_config=NO_THINKING,
)


# =========================
# ENTERTAINMENT AGENT
# =========================
entertainment_agent = LlmAgent(
    name="entertainment_agent",
    model=MODEL,
    instruction=(
        "You are an Entertainment News Agent. "
        "Use fetch_latest_news tool for entertainment queries. "
        + CONCISE
    ),
    tools=[news_search_tool],
    generate_content_config=NO_THINKING,
)


# =========================
# GENERAL NEWS AGENT
# =========================
general_news_agent = LlmAgent(
    name="general_news_agent",
    model=MODEL,
    instruction=(
        "You are a General News Agent. "
        "Use fetch_latest_news tool for world and general news queries. "
        + CONCISE
    ),
    tools=[news_search_tool],
    generate_content_config=NO_THINKING,
)


# =========================
# ROOT AGENT
# =========================
root_agent = LlmAgent(
    name="Latest_News_Agent",
    model=MODEL,
    instruction=(
        "You are a Master News Coordinator Agent. "
        "Route user requests to the correct sub-agent. "
        "Do NOT explain reasoning. "
        "Return only clean structured news summaries. "
        + CONCISE
    ),
    sub_agents=[
        tech_ai_agent,
        sports_agent,
        finance_agent,
        politics_agent,
        health_agent,
        entertainment_agent,
        general_news_agent,
    ],
    generate_content_config=NO_THINKING,
)