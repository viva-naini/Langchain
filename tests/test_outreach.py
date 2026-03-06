"""Tests for the Outreach Agent."""

import json
from unittest.mock import patch, MagicMock

from src.agents.outreach import outreach_agent


def _mock_llm_response(data: dict) -> MagicMock:
    mock = MagicMock()
    mock.content = json.dumps(data)
    return mock


SAMPLE_STATE = {
    "company_name": "Notion",
    "research_summary": "Notion is a productivity platform with Notion AI powered by LLMs.",
    "tech_stack": ["React", "Node.js"],
    "ai_initiatives": "Notion AI for writing assistance.",
    "key_contacts": [{"name": "Ivan Zhao", "title": "CEO", "relevance": "Founder"}],
    "icp_score": 8,
    "fit_reasons": ["Active AI features", "Large engineering team"],
    "recommended_angle": "LangSmith for AI observability",
}

SAMPLE_OUTREACH = {
    "email_draft": "Hi Ivan, I noticed Notion AI is doing impressive work with LLM-powered writing features. "
    "Teams scaling LLM apps often hit a wall with debugging and observability. "
    "LangSmith gives you production-grade tracing for every LLM call. "
    "Would you be open to a 15-min chat this week?",
    "subject_lines": [
        "Notion AI + LangSmith",
        "Debugging LLM calls at Notion",
        "Quick question about Notion AI stack",
    ],
    "linkedin_message": "Hi Ivan — saw Notion AI's growth. We help teams like yours debug LLM apps faster with LangSmith. Worth a quick chat?",
}


@patch("src.agents.outreach.ChatAnthropic")
def test_outreach_returns_all_fields(mock_llm_cls):
    """Test that output contains email_draft, subject_lines, and linkedin_message."""
    mock_llm_instance = MagicMock()
    mock_llm_instance.invoke.return_value = _mock_llm_response(SAMPLE_OUTREACH)
    mock_llm_cls.return_value = mock_llm_instance

    result = outreach_agent(SAMPLE_STATE)

    assert "email_draft" in result
    assert "subject_lines" in result
    assert "linkedin_message" in result
    assert isinstance(result["subject_lines"], list)
    assert len(result["subject_lines"]) >= 2


@patch("src.agents.outreach.ChatAnthropic")
def test_outreach_email_under_150_words(mock_llm_cls):
    """Test that email_draft is under 150 words."""
    mock_llm_instance = MagicMock()
    mock_llm_instance.invoke.return_value = _mock_llm_response(SAMPLE_OUTREACH)
    mock_llm_cls.return_value = mock_llm_instance

    result = outreach_agent(SAMPLE_STATE)

    word_count = len(result["email_draft"].split())
    assert word_count <= 150, f"Email is {word_count} words, expected <= 150"
