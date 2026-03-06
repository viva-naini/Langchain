"""ProspectGraph — LangGraph pipeline assembly."""

from collections.abc import Generator
from langgraph.graph import StateGraph, END

from src.state import ProspectState
from src.agents.research import research_agent
from src.agents.qualifier import qualifier_agent
from src.agents.outreach import outreach_agent
from src.agents.review import review_agent


def _route_after_qualify(state: ProspectState) -> str:
    """Route to END if low ICP score, otherwise continue to outreach."""
    if state.get("icp_score", 0) < 4:
        return "end"
    return "outreach"


def _route_after_review(state: ProspectState) -> str:
    """Route back to outreach if review failed, otherwise END."""
    if state.get("review_passed", False):
        return "end"
    return "outreach"


def build_graph() -> StateGraph:
    """Build and compile the ProspectGraph pipeline."""
    graph = StateGraph(ProspectState)

    # Add nodes
    graph.add_node("research", research_agent)
    graph.add_node("qualify", qualifier_agent)
    graph.add_node("outreach", outreach_agent)
    graph.add_node("review", review_agent)

    # Set entry point
    graph.set_entry_point("research")

    # Add edges
    graph.add_edge("research", "qualify")
    graph.add_conditional_edges(
        "qualify",
        _route_after_qualify,
        {"outreach": "outreach", "end": END},
    )
    graph.add_edge("outreach", "review")
    graph.add_conditional_edges(
        "review",
        _route_after_review,
        {"outreach": "outreach", "end": END},
    )

    return graph.compile()


# Compiled graph instance
prospect_graph = build_graph()


def stream_prospect(company_name: str) -> Generator[tuple[str, dict], None, None]:
    """Stream the ProspectGraph pipeline, yielding (node_name, partial_state) after each node."""
    initial_state: ProspectState = {"company_name": company_name}
    for chunk in prospect_graph.stream(initial_state):
        for node_name, node_output in chunk.items():
            yield node_name, node_output


def run_prospect(company_name: str) -> ProspectState:
    """Run the full ProspectGraph pipeline for a company.

    Args:
        company_name: The name of the company to prospect.

    Returns:
        The final ProspectState with all fields populated.
    """
    initial_state: ProspectState = {"company_name": company_name}
    return prospect_graph.invoke(initial_state)
