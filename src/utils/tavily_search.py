"""Tavily search wrapper for company research."""

import os
from tavily import TavilyClient


def search_company(company_name: str) -> dict:
    """Run 3 Tavily searches for a company and return raw results keyed by query type.

    Searches cover: AI initiatives, tech stack, and funding/company info.
    Returns empty results gracefully if a search fails.
    """
    client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

    queries = {
        "ai_initiatives": f"{company_name} AI machine learning initiatives projects",
        "tech_stack": f"{company_name} technology stack engineering blog infrastructure",
        "funding": f"{company_name} funding stage company size team headcount",
    }

    results = {}
    for query_type, query in queries.items():
        try:
            response = client.search(query=query, max_results=5)
            results[query_type] = response.get("results", [])
        except Exception as e:
            print(f"Warning: Tavily search failed for '{query_type}': {e}")
            results[query_type] = []

    return results
