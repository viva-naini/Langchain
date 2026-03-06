# ProspectGraph

LangGraph-powered multi-agent SDR prospecting system. Input a company name, get a qualified lead profile and personalized outreach email.

## Architecture

```
┌──────────────┐     ┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│   Research    │────▶│  Qualifier   │────▶│   Outreach   │────▶│    Review    │
│    Agent      │     │    Agent     │     │    Agent     │     │    Agent     │
└──────────────┘     └──────┬───────┘     └──────────────┘     └──────┬───────┘
                            │                                         │
                       ICP < 4?                                  Passed?
                       ▼ Yes                                     │ No (max 2)
                      END                                        └──▶ Outreach
                   (skip outreach)                                    (retry)
```

**Nodes:**
1. **Research Agent** — Tavily web search + LLM synthesis into structured company profile
2. **Qualifier Agent** — Scores against LangChain ICP rubric (1-10), identifies fit reasons and objections
3. **Outreach Agent** — Personalized cold email (<150 words) + LinkedIn message with specific research references
4. **Review Agent** — Quality gate checking specificity, tone, hallucination, CTA. Max 2 retries then force-pass

## Tech Stack

| Component | Technology |
|-----------|-----------|
| Agent Framework | LangGraph (StateGraph API) |
| LLM | Claude via `langchain-anthropic` |
| Web Research | Tavily API |
| Observability | LangSmith (tracing always on) |
| Frontend | Streamlit |
| Language | Python 3.11+ |

## Setup

```bash
# Clone and enter directory
cd ProspectGraph

# Create virtual environment
python -m venv .venv && source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your API keys:
#   TAVILY_API_KEY, ANTHROPIC_API_KEY, LANGCHAIN_API_KEY
```

### Required API Keys

- **TAVILY_API_KEY** — [tavily.com](https://tavily.com) for web search
- **ANTHROPIC_API_KEY** — [console.anthropic.com](https://console.anthropic.com) for Claude LLM
- **LANGCHAIN_API_KEY** — [smith.langchain.com](https://smith.langchain.com) for LangSmith tracing

## Usage

### Single Company (Streamlit)

```bash
streamlit run app.py
```

Enter a company name and click "Prospect". The UI shows progressive panels: Research, ICP Score, Email, LinkedIn, and a link to the LangSmith trace.

### Batch Mode

Use the "Batch Mode" tab in Streamlit — enter one company per line.

### CLI / Script

```python
from src.graph import run_prospect

result = run_prospect("Notion")
print(result["icp_score"])       # 8
print(result["email_draft"])     # Personalized email
print(result["skipped_outreach"])  # False
```

### Run Demo Examples

```bash
python run_demos.py
# Outputs saved to demo_examples/
```

Demo companies: Notion (high ICP), Replit (high ICP), Stripe (medium-high ICP), Joe's Pizza Brooklyn (low ICP, outreach skipped).

## Testing

```bash
pytest tests/ -v
```

## LangSmith Integration

All pipeline runs are traced in LangSmith. Set `LANGCHAIN_TRACING_V2=true` and `LANGCHAIN_PROJECT=prospectgraph` in your `.env`. View traces at [smith.langchain.com](https://smith.langchain.com).

## Screenshots

<!-- Add Streamlit UI screenshots here -->

## Project Structure

```
├── app.py                    # Streamlit frontend
├── run_demos.py              # Demo runner script
├── src/
│   ├── config.py             # LLM model name, env validation
│   ├── state.py              # ProspectState TypedDict
│   ├── graph.py              # LangGraph pipeline assembly
│   ├── agents/
│   │   ├── research.py       # Research Agent
│   │   ├── qualifier.py      # Qualifier Agent
│   │   ├── outreach.py       # Outreach Agent
│   │   └── review.py         # Review Agent
│   ├── prompts/
│   │   ├── research.py       # Research prompts
│   │   ├── qualifier.py      # ICP scoring rubric
│   │   ├── outreach.py       # SDR email prompts
│   │   └── review.py         # Quality review prompts
│   └── utils/
│       └── tavily_search.py  # Tavily API wrapper
├── tests/
│   ├── test_research.py
│   ├── test_qualifier.py
│   ├── test_outreach.py
│   ├── test_review.py
│   └── test_graph_e2e.py
├── demo_examples/            # Saved demo outputs
├── requirements.txt
├── pyproject.toml
└── .env.example
```
