"""Tests for the Research Agent."""

import json
from unittest.mock import patch, MagicMock

import pytest

from src.agents.research import research_agent


def _mock_llm_response(data: dict) -> MagicMock:
    """Create a mock LLM response with JSON content."""
    mock = MagicMock()
    mock.content = json.dumps(data)
    return mock


SAMPLE_RESEARCH_OUTPUT = {
    "research_summary": "Notion is a productivity platform.",
    "tech_stack": ["React", "Node.js", "PostgreSQL"],
    "ai_initiatives": "Notion AI uses LLMs for writing assistance.",
    "key_contacts": [
        {"name": "Ivan Zhao", "title": "CEO", "relevance": "Founder and decision maker"}
    ],
}


@patch("src.agents.research.search_company")
@patch("src.agents.research.ChatAnthropic")
def test_research_agent_returns_expected_keys(mock_llm_cls, mock_search):
    """Test that the research agent returns all expected state keys."""
    mock_search.return_value = {
        "ai_initiatives": [{"title": "Notion AI", "content": "Uses LLMs", "url": "https://example.com"}],
        "tech_stack": [{"title": "Stack", "content": "React, Node", "url": "https://example.com"}],
        "funding": [{"title": "Funding", "content": "Series C", "url": "https://example.com"}],
    }
    mock_llm_instance = MagicMock()
    mock_llm_instance.invoke.return_value = _mock_llm_response(SAMPLE_RESEARCH_OUTPUT)
    mock_llm_cls.return_value = mock_llm_instance

    result = research_agent({"company_name": "Notion"})

    assert "research_summary" in result
    assert "tech_stack" in result
    assert "ai_initiatives" in result
    assert "key_contacts" in result
    assert isinstance(result["tech_stack"], list)
    assert isinstance(result["key_contacts"], list)


@patch("src.agents.research.search_company")
@patch("src.agents.research.ChatAnthropic")
def test_research_agent_handles_empty_search(mock_llm_cls, mock_search):
    """Test graceful handling when Tavily returns empty results."""
    mock_search.return_value = {
        "ai_initiatives": [],
        "tech_stack": [],
        "funding": [],
    }
    empty_output = {
        "research_summary": "Not found",
        "tech_stack": [],
        "ai_initiatives": "Not found",
        "key_contacts": [],
    }
    mock_llm_instance = MagicMock()
    mock_llm_instance.invoke.return_value = _mock_llm_response(empty_output)
    mock_llm_cls.return_value = mock_llm_instance

    result = research_agent({"company_name": "Unknown Corp"})

    assert result["research_summary"] == "Not found"
    assert result["tech_stack"] == []
    assert result["ai_initiatives"] == "Not found"
    assert result["key_contacts"] == []
