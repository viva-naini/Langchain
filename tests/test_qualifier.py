"""Tests for the Qualifier Agent."""

import json
from unittest.mock import patch, MagicMock

from src.agents.qualifier import qualifier_agent


def _mock_llm_response(data: dict) -> MagicMock:
    mock = MagicMock()
    mock.content = json.dumps(data)
    return mock


HIGH_FIT_STATE = {
    "company_name": "Notion",
    "research_summary": "Notion is a productivity platform with AI features powered by LLMs.",
    "tech_stack": ["React", "Node.js", "PostgreSQL", "Python"],
    "ai_initiatives": "Notion AI uses LLMs for writing, summarization, and Q&A.",
    "key_contacts": [{"name": "Ivan Zhao", "title": "CEO", "relevance": "Founder"}],
}


@patch("src.agents.qualifier.ChatAnthropic")
def test_qualifier_high_fit(mock_llm_cls):
    """Test scoring with a high-fit company profile."""
    mock_llm_instance = MagicMock()
    mock_llm_instance.invoke.return_value = _mock_llm_response({
        "icp_score": 8,
        "fit_reasons": ["Active AI features", "Large engineering team"],
        "objection_risks": ["May have built in-house tooling"],
        "recommended_angle": "LangSmith for observability of their AI features",
    })
    mock_llm_cls.return_value = mock_llm_instance

    result = qualifier_agent(HIGH_FIT_STATE)

    assert result["icp_score"] == 8
    assert result["skipped_outreach"] is False
    assert len(result["fit_reasons"]) > 0
    assert result["recommended_angle"] != ""


@patch("src.agents.qualifier.ChatAnthropic")
def test_qualifier_low_score_skips_outreach(mock_llm_cls):
    """Test that score < 4 sets skipped_outreach flag."""
    mock_llm_instance = MagicMock()
    mock_llm_instance.invoke.return_value = _mock_llm_response({
        "icp_score": 2,
        "fit_reasons": [],
        "objection_risks": ["No AI usage", "Non-tech company"],
        "recommended_angle": "Not recommended",
    })
    mock_llm_cls.return_value = mock_llm_instance

    result = qualifier_agent({
        "company_name": "Local Pizza Shop",
        "research_summary": "A local restaurant.",
        "tech_stack": [],
        "ai_initiatives": "Not found",
        "key_contacts": [],
    })

    assert result["icp_score"] == 2
    assert result["skipped_outreach"] is True
