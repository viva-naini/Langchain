"""End-to-end tests for the ProspectGraph pipeline."""

import json
from unittest.mock import patch, MagicMock

import pytest


def _mock_llm_response(data: dict) -> MagicMock:
    mock = MagicMock()
    mock.content = json.dumps(data)
    return mock


RESEARCH_OUTPUT = {
    "research_summary": "Notion is a productivity and collaboration platform used by millions.",
    "tech_stack": ["React", "Node.js", "PostgreSQL", "Python", "Kotlin"],
    "ai_initiatives": "Notion AI uses LLMs for writing assistance, summarization, and Q&A features.",
    "key_contacts": [{"name": "Ivan Zhao", "title": "CEO", "relevance": "Founder and decision maker"}],
}

HIGH_QUALIFIER_OUTPUT = {
    "icp_score": 8,
    "fit_reasons": ["Active AI/LLM features in production", "Large engineering team"],
    "objection_risks": ["May have built proprietary LLM tooling"],
    "recommended_angle": "LangSmith for observability of Notion AI",
}

LOW_QUALIFIER_OUTPUT = {
    "icp_score": 2,
    "fit_reasons": [],
    "objection_risks": ["No AI usage", "Non-tech company"],
    "recommended_angle": "Not recommended",
}

OUTREACH_OUTPUT = {
    "email_draft": "Hi Ivan, I noticed Notion AI is doing impressive work with LLM-powered features. "
    "Teams scaling LLM apps often need better observability. LangSmith gives you tracing for every call. "
    "Open to a 15-min chat this week?",
    "subject_lines": ["Notion AI + LangSmith", "Debugging LLM calls at Notion"],
    "linkedin_message": "Hi Ivan — saw Notion AI's growth. Worth a quick chat about LLM observability?",
}

REVIEW_PASS_OUTPUT = {"review_passed": True, "review_feedback": ""}
REVIEW_FAIL_OUTPUT = {"review_passed": False, "review_feedback": "Email too generic. Add specifics."}


def _setup_mock_llm(mock_cls, responses: list[dict]):
    """Configure mock LLM to return a sequence of responses."""
    mock_instance = MagicMock()
    mock_instance.invoke.side_effect = [_mock_llm_response(r) for r in responses]
    mock_cls.return_value = mock_instance


@patch("src.agents.research.search_company")
@patch("src.agents.review.ChatAnthropic")
@patch("src.agents.outreach.ChatAnthropic")
@patch("src.agents.qualifier.ChatAnthropic")
@patch("src.agents.research.ChatAnthropic")
def test_full_pipeline(mock_research_llm, mock_qual_llm, mock_outreach_llm, mock_review_llm, mock_search):
    """Test full pipeline: research -> qualify -> outreach -> review (pass)."""
    from src.graph import run_prospect

    mock_search.return_value = {
        "ai_initiatives": [{"title": "Notion AI", "content": "Uses LLMs", "url": "https://example.com"}],
        "tech_stack": [{"title": "Stack", "content": "React, Node", "url": "https://example.com"}],
        "funding": [{"title": "Series C", "content": "$275M", "url": "https://example.com"}],
    }

    _setup_mock_llm(mock_research_llm, [RESEARCH_OUTPUT])
    _setup_mock_llm(mock_qual_llm, [HIGH_QUALIFIER_OUTPUT])
    _setup_mock_llm(mock_outreach_llm, [OUTREACH_OUTPUT])
    _setup_mock_llm(mock_review_llm, [REVIEW_PASS_OUTPUT])

    result = run_prospect("Notion")

    assert result["company_name"] == "Notion"
    assert result["icp_score"] == 8
    assert result["review_passed"] is True
    assert result["email_draft"] != ""
    assert result["skipped_outreach"] is False


@patch("src.agents.research.search_company")
@patch("src.agents.qualifier.ChatAnthropic")
@patch("src.agents.research.ChatAnthropic")
def test_low_icp_skips_outreach(mock_research_llm, mock_qual_llm, mock_search):
    """Test that a low ICP score skips outreach and goes to END."""
    from src.graph import run_prospect

    mock_search.return_value = {"ai_initiatives": [], "tech_stack": [], "funding": []}

    _setup_mock_llm(mock_research_llm, [RESEARCH_OUTPUT])
    _setup_mock_llm(mock_qual_llm, [LOW_QUALIFIER_OUTPUT])

    result = run_prospect("Local Pizza Shop")

    assert result["icp_score"] == 2
    assert result["skipped_outreach"] is True
    assert result.get("email_draft") is None or result.get("email_draft") == ""


@patch("src.agents.research.search_company")
@patch("src.agents.review.ChatAnthropic")
@patch("src.agents.outreach.ChatAnthropic")
@patch("src.agents.qualifier.ChatAnthropic")
@patch("src.agents.research.ChatAnthropic")
def test_review_loop_routes_back_to_outreach(
    mock_research_llm, mock_qual_llm, mock_outreach_llm, mock_review_llm, mock_search
):
    """Test that review failure routes back to outreach, then passes on retry."""
    from src.graph import run_prospect

    mock_search.return_value = {
        "ai_initiatives": [{"title": "AI", "content": "Uses LLMs", "url": "https://example.com"}],
        "tech_stack": [],
        "funding": [],
    }

    _setup_mock_llm(mock_research_llm, [RESEARCH_OUTPUT])
    _setup_mock_llm(mock_qual_llm, [HIGH_QUALIFIER_OUTPUT])

    # Outreach called twice (initial + retry after review failure)
    outreach_instance = MagicMock()
    outreach_instance.invoke.side_effect = [
        _mock_llm_response(OUTREACH_OUTPUT),
        _mock_llm_response(OUTREACH_OUTPUT),
    ]
    mock_outreach_llm.return_value = outreach_instance

    # Review fails first, passes second
    review_instance = MagicMock()
    review_instance.invoke.side_effect = [
        _mock_llm_response(REVIEW_FAIL_OUTPUT),
        _mock_llm_response(REVIEW_PASS_OUTPUT),
    ]
    mock_review_llm.return_value = review_instance

    result = run_prospect("Notion")

    assert result["review_passed"] is True
    assert result["review_attempts"] == 2
