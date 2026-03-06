"""Outreach Agent — generates personalized cold email and LinkedIn message."""

import json
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import SystemMessage, HumanMessage

from src.config import LLM_MODEL_NAME
from src.state import ProspectState
from src.prompts.outreach import OUTREACH_SYSTEM_PROMPT, OUTREACH_USER_PROMPT


def outreach_agent(state: ProspectState) -> dict:
    """Generate personalized outreach content based on research and qualification.

    Returns partial state update with email_draft, subject_lines, and linkedin_message.
    """
    review_feedback_section = ""
    if state.get("review_feedback"):
        review_feedback_section = (
            f"IMPORTANT — Previous draft was rejected. Fix these issues:\n{state['review_feedback']}"
        )

    user_prompt = OUTREACH_USER_PROMPT.format(
        company_name=state["company_name"],
        research_summary=state.get("research_summary", "Not available"),
        fit_reasons=", ".join(state.get("fit_reasons", [])),
        recommended_angle=state.get("recommended_angle", "Not available"),
        key_contacts=json.dumps(state.get("key_contacts", []), indent=2),
        review_feedback=review_feedback_section,
    )

    llm = ChatAnthropic(model=LLM_MODEL_NAME, temperature=0.7)
    messages = [
        SystemMessage(content=OUTREACH_SYSTEM_PROMPT),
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
            raise ValueError(f"Failed to parse outreach output as JSON after retry: {e}\nRaw: {content}")

    return {
        "email_draft": data.get("email_draft", ""),
        "subject_lines": data.get("subject_lines", []),
        "linkedin_message": data.get("linkedin_message", ""),
    }
