"""Tests for the Review Agent."""

import json
from unittest.mock import patch, MagicMock

from src.agents.review import review_agent


def _mock_llm_response(data: dict) -> MagicMock:
    mock = MagicMock()
    mock.content = json.dumps(data)
    return mock


BASE_STATE = {
    "company_name": "Notion",
    "research_summary": "Notion is a productivity platform with AI features.",
    "email_draft": "Hi Ivan, great work on Notion AI. Let's chat about LangSmith.",
    "subject_lines": ["Notion AI + LangSmith"],
    "linkedin_message": "Hi Ivan, let's connect about Notion AI.",
    "review_attempts": 0,
}


@patch("src.agents.review.ChatAnthropic")
def test_review_pass(mock_llm_cls):
    """Test that a passing review returns review_passed=True."""
    mock_llm_instance = MagicMock()
    mock_llm_instance.invoke.return_value = _mock_llm_response({
        "review_passed": True,
        "review_feedback": "",
    })
    mock_llm_cls.return_value = mock_llm_instance

    result = review_agent(BASE_STATE)

    assert result["review_passed"] is True
    assert result["review_feedback"] == ""
    assert result["review_attempts"] == 1


@patch("src.agents.review.ChatAnthropic")
def test_review_fail_returns_feedback(mock_llm_cls):
    """Test that a failing review returns actionable feedback."""
    mock_llm_instance = MagicMock()
    mock_llm_instance.invoke.return_value = _mock_llm_response({
        "review_passed": False,
        "review_feedback": "Email is too generic. Add a specific reference to Notion AI's writing features.",
    })
    mock_llm_cls.return_value = mock_llm_instance

    result = review_agent(BASE_STATE)

    assert result["review_passed"] is False
    assert len(result["review_feedback"]) > 0
    assert result["review_attempts"] == 1


def test_review_force_pass_after_2_retries():
    """Test that review force-passes after 2 attempts (no LLM call needed)."""
    state = {**BASE_STATE, "review_attempts": 2}

    result = review_agent(state)

    assert result["review_passed"] is True
    assert "Force-passed" in result["review_feedback"]
    assert result["review_attempts"] == 3
