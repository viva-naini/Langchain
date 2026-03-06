"""Qualifier Agent — scores company fit against LangChain ICP."""

import json
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import SystemMessage, HumanMessage

from src.config import LLM_MODEL_NAME
from src.state import ProspectState
from src.prompts.qualifier import QUALIFIER_SYSTEM_PROMPT, QUALIFIER_USER_PROMPT


def qualifier_agent(state: ProspectState) -> dict:
    """Score a company against LangChain ICP criteria.

    Returns partial state update with qualification fields.
    Sets skipped_outreach=True if icp_score < 4.
    """
    user_prompt = QUALIFIER_USER_PROMPT.format(
        company_name=state["company_name"],
        research_summary=state.get("research_summary", "Not available"),
        tech_stack=", ".join(state.get("tech_stack", [])),
        ai_initiatives=state.get("ai_initiatives", "Not available"),
        key_contacts=json.dumps(state.get("key_contacts", []), indent=2),
    )

    llm = ChatAnthropic(model=LLM_MODEL_NAME, temperature=0)
    messages = [
        SystemMessage(content=QUALIFIER_SYSTEM_PROMPT),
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
            raise ValueError(f"Failed to parse qualifier output as JSON after retry: {e}\nRaw: {content}")

    icp_score = int(data.get("icp_score", 1))

    return {
        "icp_score": icp_score,
        "fit_reasons": data.get("fit_reasons", []),
        "objection_risks": data.get("objection_risks", []),
        "recommended_angle": data.get("recommended_angle", ""),
        "skipped_outreach": icp_score < 4,
    }
