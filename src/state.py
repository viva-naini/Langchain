"""ProspectGraph state definition."""

from typing import TypedDict


class ProspectState(TypedDict, total=False):
    """State shared across all agents in the ProspectGraph pipeline."""

    # Input
    company_name: str

    # Research Agent outputs
    research_summary: str
    tech_stack: list[str]
    ai_initiatives: str
    key_contacts: list[dict]

    # Qualifier Agent outputs
    icp_score: int
    fit_reasons: list[str]
    objection_risks: list[str]
    recommended_angle: str
    skipped_outreach: bool

    # Outreach Agent outputs
    email_draft: str
    subject_lines: list[str]
    linkedin_message: str

    # Review Agent outputs
    review_passed: bool
    review_feedback: str
    review_attempts: int
