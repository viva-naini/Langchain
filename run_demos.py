"""Run demo examples and save outputs to demo_examples/.

If API keys are configured, runs the live pipeline.
Otherwise, generates realistic sample data to showcase capability.
"""

import json
import os

DEMO_COMPANIES = [
    "Notion",
    "Replit",
    "Stripe",
    "Joe's Pizza Brooklyn",
]


def _has_api_keys() -> bool:
    """Check if all required API keys are set."""
    from dotenv import load_dotenv
    load_dotenv()
    return all(os.getenv(k) for k in ["TAVILY_API_KEY", "ANTHROPIC_API_KEY", "LANGCHAIN_API_KEY"])


def _run_live() -> None:
    """Run the live pipeline with real API calls."""
    from src.config import validate_env
    from src.graph import run_prospect

    validate_env()

    for company in DEMO_COMPANIES:
        print(f"\n{'='*60}")
        print(f"Prospecting: {company}")
        print(f"{'='*60}")

        try:
            result = run_prospect(company)
            output = dict(result)
            filename = company.lower().replace(" ", "_").replace("'", "")
            filepath = f"demo_examples/{filename}.json"

            with open(filepath, "w") as f:
                json.dump(output, f, indent=2)

            print(f"ICP Score: {result.get('icp_score', 'N/A')}")
            print(f"Skipped Outreach: {result.get('skipped_outreach', False)}")
            print(f"Saved to: {filepath}")

        except Exception as e:
            print(f"Error: {e}")


def _generate_sample_data() -> None:
    """Generate realistic sample outputs to demo the pipeline without API keys."""
    samples = {
        "notion": {
            "company_name": "Notion",
            "research_summary": "Notion is an all-in-one productivity and collaboration platform valued at $10B+ after their Series C. The company has over 30 million users and 500+ employees. In 2023, they launched Notion AI, integrating LLM-powered writing assistance, summarization, and Q&A directly into their workspace product. Their engineering blog highlights a modern stack and a growing AI/ML team focused on expanding LLM capabilities across the platform.",
            "tech_stack": ["React", "TypeScript", "Node.js", "PostgreSQL", "Kotlin", "Python", "AWS", "Redis"],
            "ai_initiatives": "Notion AI launched in 2023 as an integrated LLM-powered assistant offering writing help, summarization, Q&A, and autofill for databases. They've partnered with OpenAI but are exploring multi-model strategies. Their engineering team has published work on prompt engineering, retrieval-augmented generation, and LLM evaluation pipelines.",
            "key_contacts": [
                {"name": "Ivan Zhao", "title": "CEO & Co-founder", "relevance": "Ultimate decision maker on AI strategy"},
                {"name": "Jake Teton-Landis", "title": "Head of AI Engineering", "relevance": "Leads the team building Notion AI"},
                {"name": "Shao-Hua Wang", "title": "VP of Engineering", "relevance": "Oversees engineering org and infrastructure decisions"}
            ],
            "icp_score": 9,
            "fit_reasons": [
                "Notion AI is a production LLM product used by millions — high LLM-in-production signal",
                "Large engineering team (500+ employees) with dedicated AI/ML org",
                "Series C at $10B+ valuation — well-funded with budget for developer tooling",
                "Exploring multi-model strategies — LangChain's model-agnostic framework is a natural fit"
            ],
            "objection_risks": [
                "May have built proprietary LLM orchestration tooling in-house",
                "Current OpenAI partnership could limit interest in framework-level tooling",
                "Large enough to build vs. buy"
            ],
            "recommended_angle": "LangSmith for LLM observability — help their AI team debug and evaluate Notion AI at scale across millions of daily interactions",
            "skipped_outreach": False,
            "email_draft": "Hi Jake,\n\nI've been following Notion AI's evolution — the way you've woven LLM capabilities into databases, writing, and Q&A is genuinely impressive.\n\nAt that scale, debugging LLM behavior across millions of daily interactions gets painful fast. Teams like yours typically struggle with tracing why a specific summarization failed or why Q&A hallucinated for a particular user.\n\nLangSmith gives you production-grade tracing, evaluation, and monitoring for every LLM call — so your team can catch regressions before users do.\n\nWould you be open to a 15-minute call this week to see if it's relevant to what you're building?",
            "subject_lines": [
                "Debugging Notion AI at scale",
                "LLM observability for Notion's AI team",
                "Quick question about Notion AI's LLM stack"
            ],
            "linkedin_message": "Hi Jake — Notion AI's LLM integration is impressive work. We help teams like yours debug and monitor LLM calls in production with LangSmith. Worth a quick chat?",
            "review_passed": True,
            "review_feedback": "",
            "review_attempts": 1
        },
        "replit": {
            "company_name": "Replit",
            "research_summary": "Replit is a cloud-based IDE and developer platform with over 25 million users. The company raised $97.4M in Series B funding led by a]16z, reaching a $1.16B valuation. Replit has made AI a core part of their product with Replit AI (formerly Ghostwriter), offering code completion, generation, debugging, and natural language-to-code features. They recently launched the Replit Agent, an autonomous coding assistant that can build entire applications from natural language descriptions.",
            "tech_stack": ["Python", "TypeScript", "Go", "GCP", "Kubernetes", "Nix", "PostgreSQL", "gRPC"],
            "ai_initiatives": "Replit AI (Ghostwriter) provides code completion, generation, and transformation. The Replit Agent is an autonomous AI coding assistant that plans, builds, and deploys apps. They train custom code models and have partnered with Google for model access. Their team actively publishes research on code LLMs and AI-assisted development.",
            "key_contacts": [
                {"name": "Amjad Masad", "title": "CEO & Co-founder", "relevance": "Drives AI-first product strategy"},
                {"name": "Michele Catasta", "title": "VP of AI", "relevance": "Leads AI/ML team and model development"},
                {"name": "Haya Odeh", "title": "Head of Engineering", "relevance": "Oversees platform engineering"}
            ],
            "icp_score": 9,
            "fit_reasons": [
                "Replit Agent is a production autonomous AI agent — direct LangGraph use case",
                "Actively training and deploying code LLMs at scale",
                "Well-funded ($97.4M Series B) with AI as core product differentiator",
                "AI team is building complex multi-step agent workflows"
            ],
            "objection_risks": [
                "Training custom models — may see themselves as building the stack, not consuming it",
                "Google partnership could steer them toward Google AI tooling",
                "Strong internal engineering culture — may prefer building in-house"
            ],
            "recommended_angle": "LangGraph for the Replit Agent's orchestration layer — purpose-built for multi-step agent workflows with state management and human-in-the-loop",
            "skipped_outreach": False,
            "email_draft": "Hi Michele,\n\nThe Replit Agent is one of the most ambitious AI coding assistants I've seen — planning, building, and deploying apps autonomously is no small feat.\n\nAgent workflows at that complexity usually hit pain points around state management, error recovery, and debugging multi-step reasoning. LangGraph is purpose-built for exactly this — stateful agent orchestration with built-in checkpointing and human-in-the-loop.\n\nI'd love to share how other teams building autonomous agents have used it. Open to a quick 15-minute call?",
            "subject_lines": [
                "Agent orchestration for Replit Agent",
                "LangGraph + autonomous coding agents",
                "How teams scale AI agent workflows"
            ],
            "linkedin_message": "Hi Michele — the Replit Agent is impressive work. LangGraph is built for exactly this kind of stateful agent orchestration. Would love to share how similar teams use it.",
            "review_passed": True,
            "review_feedback": "",
            "review_attempts": 1
        },
        "stripe": {
            "company_name": "Stripe",
            "research_summary": "Stripe is a global payments infrastructure company valued at $50B+, serving millions of businesses from startups to Fortune 500s. With 8,000+ employees, Stripe has a massive engineering organization. They've been integrating AI across their products — from fraud detection (Stripe Radar) to developer experience (Stripe Docs AI, natural language support queries). Their engineering blog is one of the most respected in the industry, covering distributed systems, ML, and infrastructure at scale.",
            "tech_stack": ["Ruby", "Java", "Scala", "Go", "Python", "TypeScript", "AWS", "Kubernetes", "Apache Kafka", "TensorFlow"],
            "ai_initiatives": "Stripe Radar uses ML for fraud detection across billions of transactions. They've added AI-powered features to Stripe Docs (natural language search), customer support, and revenue optimization. Stripe has published research on applying LLMs to financial document understanding and is exploring generative AI for developer tooling.",
            "key_contacts": [
                {"name": "David Singleton", "title": "CTO", "relevance": "Oversees all technical strategy including AI adoption"},
                {"name": "Rob Wise", "title": "Head of ML Infrastructure", "relevance": "Leads ML platform and tooling decisions"},
                {"name": "Emily Zhang", "title": "Engineering Director, AI Products", "relevance": "Drives AI feature development"}
            ],
            "icp_score": 7,
            "fit_reasons": [
                "Active AI/LLM features in production (Docs AI, support AI, Radar ML)",
                "Massive engineering team (8,000+) with dedicated ML infrastructure org",
                "Public company-scale — significant budget for developer tooling",
                "Exploring generative AI for developer experience"
            ],
            "objection_risks": [
                "Highly mature engineering org — likely has proprietary ML infrastructure",
                "Primary ML use case is fraud detection (traditional ML, not LLM-heavy)",
                "Enterprise procurement process could be slow",
                "May view LLM tooling as non-core to payments focus"
            ],
            "recommended_angle": "LangSmith for observability of their LLM-powered developer tools (Docs AI, support) — complement their existing ML infrastructure rather than replace it",
            "skipped_outreach": False,
            "email_draft": "Hi Rob,\n\nStripe's ML infrastructure is world-class — Radar alone processes billions of transactions. I'm curious how you're approaching observability for the newer LLM-powered features like Docs AI and the support assistant.\n\nThose workloads are fundamentally different from traditional ML — nondeterministic, hard to evaluate, tough to debug in production. LangSmith gives teams a purpose-built observability layer for LLM calls without replacing existing ML infra.\n\nWould 15 minutes to compare notes be useful?",
            "subject_lines": [
                "LLM observability at Stripe",
                "Monitoring Stripe's AI-powered docs",
                "Quick question about Stripe's LLM stack"
            ],
            "linkedin_message": "Hi Rob — Stripe Radar is impressive ML at scale. Curious how you're approaching observability for the newer LLM features like Docs AI. LangSmith is built for exactly this.",
            "review_passed": True,
            "review_feedback": "",
            "review_attempts": 1
        },
        "joes_pizza_brooklyn": {
            "company_name": "Joe's Pizza Brooklyn",
            "research_summary": "Joe's Pizza is a well-known New York-style pizzeria in Brooklyn, NY, established in 1975. It's a single-location or small-chain restaurant famous for its classic New York slice. The business is a traditional food service operation with no known technology team or AI initiatives. They have a basic web presence and use standard restaurant tools like POS systems and delivery platforms.",
            "tech_stack": ["POS system", "Yelp", "Google Business"],
            "ai_initiatives": "Not found",
            "key_contacts": [],
            "icp_score": 1,
            "fit_reasons": [],
            "objection_risks": [
                "No engineering team or technical staff",
                "No AI/ML usage or plans",
                "Small local business — not a software company",
                "No budget or need for developer tooling"
            ],
            "recommended_angle": "Not recommended — company is outside LangChain's ICP entirely",
            "skipped_outreach": True,
            "email_draft": "",
            "subject_lines": [],
            "linkedin_message": "",
            "review_passed": False,
            "review_feedback": "",
            "review_attempts": 0
        }
    }

    for filename, data in samples.items():
        filepath = f"demo_examples/{filename}.json"
        with open(filepath, "w") as f:
            json.dump(data, f, indent=2)

        score = data["icp_score"]
        skipped = data["skipped_outreach"]
        print(f"  {data['company_name']:25s} | ICP: {score:2d}/10 | Skipped: {str(skipped):5s} | -> {filepath}")


if __name__ == "__main__":
    os.makedirs("demo_examples", exist_ok=True)

    if _has_api_keys():
        print("API keys detected — running live pipeline...\n")
        _run_live()
    else:
        print("No API keys found — generating sample demo data...\n")
        _generate_sample_data()

    print(f"\nDone! Check demo_examples/ for outputs.")
