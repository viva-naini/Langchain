"""Research Agent — gathers and synthesizes company information."""

import json
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import SystemMessage, HumanMessage

from src.config import LLM_MODEL_NAME
from src.state import ProspectState
from src.prompts.research import RESEARCH_SYSTEM_PROMPT, RESEARCH_USER_PROMPT
from src.utils.tavily_search import search_company


def _format_results(results: list[dict]) -> str:
    """Format Tavily search results into readable text."""
    if not results:
        return "No results found."
    lines = []
    for r in results:
        lines.append(f"- {r.get('title', 'N/A')}: {r.get('content', 'N/A')}")
        if r.get("url"):
            lines.append(f"  Source: {r['url']}")
    return "\n".join(lines)


def research_agent(state: ProspectState) -> dict:
    """Research a company using Tavily search and LLM synthesis.

    Returns partial state update with research fields.
    """
    company_name = state["company_name"]
    search_results = search_company(company_name)

    user_prompt = RESEARCH_USER_PROMPT.format(
        company_name=company_name,
        ai_results=_format_results(search_results.get("ai_initiatives", [])),
        tech_results=_format_results(search_results.get("tech_stack", [])),
        funding_results=_format_results(search_results.get("funding", [])),
    )

    llm = ChatAnthropic(model=LLM_MODEL_NAME, temperature=0)
    messages = [
        SystemMessage(content=RESEARCH_SYSTEM_PROMPT),
        HumanMessage(content=user_prompt),
    ]

    response = llm.invoke(messages)
    content = response.content.strip()

    # Parse JSON with retry on failure
    try:
        data = json.loads(content)
    except json.JSONDecodeError:
        # Retry with stricter prompt
        retry_messages = messages + [
            HumanMessage(
                content="Your previous response was not valid JSON. "
                "Please return ONLY a valid JSON object with the exact schema specified, nothing else."
            ),
        ]
        response = llm.invoke(retry_messages)
        content = response.content.strip()
        try:
            data = json.loads(content)
        except json.JSONDecodeError as e:
            raise ValueError(f"Failed to parse research output as JSON after retry: {e}\nRaw output: {content}")

    return {
        "research_summary": data.get("research_summary", "Not found"),
        "tech_stack": data.get("tech_stack", []),
        "ai_initiatives": data.get("ai_initiatives", "Not found"),
        "key_contacts": data.get("key_contacts", []),
    }
