"""Review Agent — quality gate for outreach content."""

import json
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import SystemMessage, HumanMessage

from src.config import LLM_MODEL_NAME
from src.state import ProspectState
from src.prompts.review import REVIEW_SYSTEM_PROMPT, REVIEW_USER_PROMPT


def review_agent(state: ProspectState) -> dict:
    """Review outreach content quality. Force-passes after 2 failed attempts.

    Returns partial state update with review_passed, review_feedback, and review_attempts.
    """
    review_attempts = state.get("review_attempts", 0) + 1

    # Force-pass after 2 retries
    if review_attempts > 2:
        return {
            "review_passed": True,
            "review_feedback": "WARNING: Force-passed after 2 review attempts. Manual review recommended.",
            "review_attempts": review_attempts,
        }

    user_prompt = REVIEW_USER_PROMPT.format(
        company_name=state["company_name"],
        research_summary=state.get("research_summary", ""),
        email_draft=state.get("email_draft", ""),
        subject_lines=", ".join(state.get("subject_lines", [])),
        linkedin_message=state.get("linkedin_message", ""),
    )

    llm = ChatAnthropic(model=LLM_MODEL_NAME, temperature=0)
    messages = [
        SystemMessage(content=REVIEW_SYSTEM_PROMPT),
        HumanMessage(content=user_prompt),
    ]

    response = llm.invoke(messages)
    content = response.content.strip()

    try:
        data = json.loads(content)
    except json.JSONDecodeError:
        retry_messages = messages + [
            HumanMessage(
                content="Your previous response was not valid JSON. "
                "Return ONLY a valid JSON object with the exact schema specified."
            ),
        ]
        response = llm.invoke(retry_messages)
        content = response.content.strip()
        try:
            data = json.loads(content)
        except json.JSONDecodeError as e:
            raise ValueError(f"Failed to parse review output as JSON after retry: {e}\nRaw: {content}")

    return {
        "review_passed": bool(data.get("review_passed", False)),
        "review_feedback": data.get("review_feedback", ""),
        "review_attempts": review_attempts,
    }
