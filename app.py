"""ProspectGraph — Streamlit frontend."""

import json
import os
import time
import streamlit as st
from src.config import validate_env

st.set_page_config(page_title="ProspectGraph", page_icon="🎯", layout="wide")

# Check if API keys are available
DEMO_MODE = False
try:
    validate_env()
    from src.graph import run_prospect, stream_prospect
except EnvironmentError:
    DEMO_MODE = True

NODE_LABELS = {
    "research": "Research Agent",
    "qualify": "Qualifier Agent",
    "outreach": "Outreach Agent",
    "review": "Review Agent",
}


def _load_demo_data() -> dict[str, dict]:
    """Load all pre-built demo examples keyed by company name (lowercased)."""
    demos = {}
    demo_dir = os.path.join(os.path.dirname(__file__), "demo_examples")
    if os.path.isdir(demo_dir):
        for fname in os.listdir(demo_dir):
            if fname.endswith(".json"):
                with open(os.path.join(demo_dir, fname)) as f:
                    data = json.load(f)
                    demos[data["company_name"].lower()] = data
    return demos


if DEMO_MODE:
    DEMO_DATA = _load_demo_data()


def _get_node_summary(node_name: str, output: dict) -> str:
    """Generate a human-readable summary for a node's output."""
    if node_name == "research":
        n_tech = len(output.get("tech_stack", []))
        n_contacts = len(output.get("key_contacts", []))
        return f"Found {n_tech} tech stack items, {n_contacts} contacts"
    elif node_name == "qualify":
        score = output.get("icp_score", "?")
        skipped = output.get("skipped_outreach", False)
        status = "outreach skipped" if skipped else "proceeding to outreach"
        return f"ICP Score: {score}/10 -- {status}"
    elif node_name == "outreach":
        word_count = len(output.get("email_draft", "").split())
        return f"Generated email ({word_count} words) + LinkedIn message"
    elif node_name == "review":
        passed = output.get("review_passed", False)
        attempt = output.get("review_attempts", "?")
        status = "Passed" if passed else "Failed -- routing back to outreach"
        return f"{status} (attempt {attempt})"
    return ""


def _simulate_demo_stream(data: dict):
    """Simulate streaming for demo mode by splitting data into node-sized chunks."""
    node_keys = {
        "research": ["research_summary", "tech_stack", "ai_initiatives", "key_contacts"],
        "qualify": ["icp_score", "fit_reasons", "objection_risks", "recommended_angle", "skipped_outreach"],
        "outreach": ["email_draft", "subject_lines", "linkedin_message"],
        "review": ["review_passed", "review_feedback", "review_attempts"],
    }
    for node_name, keys in node_keys.items():
        output = {k: data[k] for k in keys if k in data}
        if not output:
            continue
        time.sleep(0.5)
        yield node_name, output


def _prospect_batch(company_name: str) -> dict:
    """Run live pipeline or return demo data (non-streaming, for batch mode)."""
    if not DEMO_MODE:
        return run_prospect(company_name)
    key = company_name.lower().strip()
    for demo_key, data in DEMO_DATA.items():
        if key in demo_key or demo_key in key:
            return data
    return None


st.title("ProspectGraph")
st.caption("LangGraph-powered multi-agent SDR prospecting system")

if DEMO_MODE:
    st.info(
        f"**Demo Mode** — No API keys detected. Showing pre-built results for: "
        f"{', '.join(d['company_name'] for d in DEMO_DATA.values())}. "
        f"Add API keys to `.env` to run the live pipeline."
    )

# Graph topology visualization
with st.expander("Pipeline Architecture", expanded=False):
    st.markdown("""
```mermaid
graph LR
    A[Research Agent] --> B[Qualifier Agent]
    B -->|ICP >= 4| C[Outreach Agent]
    B -->|ICP < 4| E[END: Not ICP]
    C --> D[Review Agent]
    D -->|Passed| F[END: Complete]
    D -->|Failed & retries < 2| C
    D -->|Failed & retries >= 2| F
```
""")

# --- Tabs for single vs batch mode ---
tab_single, tab_batch = st.tabs(["Single Company", "Batch Mode"])

with tab_single:
    company_name = st.text_input("Company Name", placeholder="e.g., Notion")
    run_button = st.button("Prospect", type="primary", key="single_run")

    if run_button and company_name:
        # --- Agent Chain of Thought ---
        st.subheader("Agent Trace")
        result = {}
        trace_container = st.container()

        # Choose stream source
        if DEMO_MODE:
            key = company_name.lower().strip()
            demo_match = None
            for demo_key, data in DEMO_DATA.items():
                if key in demo_key or demo_key in key:
                    demo_match = data
                    break
            if demo_match is None:
                st.warning(
                    f"No demo data for '{company_name}'. "
                    f"Try: {', '.join(d['company_name'] for d in DEMO_DATA.values())}"
                )
                st.stop()
            node_stream = _simulate_demo_stream(demo_match)
        else:
            node_stream = stream_prospect(company_name)

        step_count = 0
        trace_steps = []
        spinner_placeholder = st.empty()
        spinner_placeholder.info("Running pipeline...")
        try:
            for node_name, node_output in node_stream:
                step_count += 1
                result.update(node_output)
                label = NODE_LABELS.get(node_name, node_name)
                label = NODE_LABELS.get(node_name, node_name)
                summary = _get_node_summary(node_name, node_output)
                spinner_placeholder.info(f"Running pipeline... **{label}** complete ({step_count}/4)")
                trace_steps.append((step_count, label, summary, node_output))
        except Exception as e:
            spinner_placeholder.empty()
            st.error(f"Pipeline error at step {step_count}: {e}")
            st.stop()

        spinner_placeholder.success(f"Pipeline complete — {step_count} steps")

        if not result:
            st.warning("No results returned from pipeline.")
            st.stop()

        # Render trace steps
        with trace_container:
            for i, label, summary, output in trace_steps:
                with st.expander(f"Step {i}: {label} -- {summary}", expanded=False):
                    st.json(output)

        st.divider()

        # --- Full Results ---
        # Research Panel
        st.subheader("Research")
        st.write(result.get("research_summary", "N/A"))

        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**Tech Stack**")
            tech = result.get("tech_stack", [])
            st.write(", ".join(tech) if tech else "Not found")
        with col2:
            st.markdown("**AI Initiatives**")
            st.write(result.get("ai_initiatives", "Not found"))

        if result.get("key_contacts"):
            st.markdown("**Key Contacts**")
            for contact in result["key_contacts"]:
                st.write(f"- **{contact.get('name', 'N/A')}** -- {contact.get('title', 'N/A')} ({contact.get('relevance', '')})")

        # ICP Score Card
        st.subheader("ICP Qualification")
        score = result.get("icp_score", 0)
        if score >= 7:
            color = "green"
        elif score >= 4:
            color = "orange"
        else:
            color = "red"

        st.markdown(
            f'<div style="background-color: {color}; color: white; padding: 20px; '
            f'border-radius: 10px; text-align: center; font-size: 24px; margin-bottom: 16px;">'
            f'ICP Score: {score}/10</div>',
            unsafe_allow_html=True,
        )

        if result.get("fit_reasons"):
            st.markdown("**Fit Reasons:** " + ", ".join(result["fit_reasons"]))
        if result.get("objection_risks"):
            st.markdown("**Objection Risks:** " + ", ".join(result["objection_risks"]))
        if result.get("recommended_angle"):
            st.markdown(f"**Recommended Angle:** {result['recommended_angle']}")

        # Outreach or Skip
        if result.get("skipped_outreach"):
            st.warning("Not ICP -- outreach skipped")
        else:
            # Email Draft
            st.subheader("Email Draft")
            if result.get("subject_lines"):
                st.markdown("**Subject Lines:**")
                for subj in result["subject_lines"]:
                    st.code(subj, language=None)

            email = result.get("email_draft", "")
            st.text_area("Email Body", value=email, height=200, key="email_copy")

            # LinkedIn Message
            st.subheader("LinkedIn Message")
            linkedin = result.get("linkedin_message", "")
            st.text_area("LinkedIn", value=linkedin, height=100, key="linkedin_copy")

            # Review status
            if result.get("review_passed"):
                if "Force-passed" in result.get("review_feedback", ""):
                    st.warning(f"Review: {result['review_feedback']}")
                else:
                    st.success(f"Review passed (attempt {result.get('review_attempts', '?')})")
            if result.get("review_feedback") and "Force-passed" not in result.get("review_feedback", ""):
                st.info(f"Review feedback: {result['review_feedback']}")

        # Trace link
        st.subheader("Trace")
        st.markdown("[View in LangSmith](https://smith.langchain.com/) (check your project traces)")

with tab_batch:
    st.markdown("Enter one company per line:")
    batch_input = st.text_area("Companies", placeholder="Notion\nReplit\nStripe", height=150, key="batch_input")
    batch_button = st.button("Run Batch", type="primary", key="batch_run")

    if batch_button and batch_input:
        companies = [c.strip() for c in batch_input.strip().split("\n") if c.strip()]
        results = []

        progress_bar = st.progress(0)
        for i, company in enumerate(companies):
            with st.spinner(f"Prospecting {company} ({i+1}/{len(companies)})..."):
                try:
                    result = _prospect_batch(company)
                    if result is None:
                        results.append({"company_name": company, "error": "No demo data available"})
                    else:
                        results.append(result)
                except Exception as e:
                    st.error(f"Error for {company}: {e}")
                    results.append({"company_name": company, "error": str(e)})
            progress_bar.progress((i + 1) / len(companies))

        # Summary table
        st.subheader("Batch Results")
        for r in results:
            if "error" in r:
                st.error(f"**{r['company_name']}**: {r['error']}")
                continue

            score = r.get("icp_score", 0)
            if score >= 7:
                color = "🟢"
            elif score >= 4:
                color = "🟡"
            else:
                color = "🔴"

            with st.expander(f"{color} {r['company_name']} — ICP: {score}/10"):
                st.write(r.get("research_summary", "N/A"))
                if r.get("skipped_outreach"):
                    st.warning("Outreach skipped (low ICP)")
                else:
                    st.markdown("**Email:**")
                    st.text_area("", value=r.get("email_draft", ""), height=150, key=f"batch_email_{r['company_name']}")
                    st.markdown("**LinkedIn:**")
                    st.text_area("", value=r.get("linkedin_message", ""), height=80, key=f"batch_li_{r['company_name']}")
