"""
Tariff & Regulatory Research Agent using Tavily Search API.
Provides consumers with real-time utility circulars, tariff notices, and official dispute guidelines.
"""
from typing import List, Dict, Any, Optional
import httpx
from config import TAVILY_API_KEY


def search_utility_notices(query: str, api_key: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    Queries Tavily Search API for official electricity board tariff orders or consumer notices.
    """
    key = api_key or TAVILY_API_KEY
    if not key:
        return []

    url = "https://api.tavily.com/search"
    payload = {
        "api_key": key,
        "query": query,
        "search_depth": "basic",
        "include_answer": True,
        "max_results": 4
    }

    try:
        with httpx.Client(timeout=10.0) as client:
            resp = client.post(url, json=payload)
            if resp.status_code == 200:
                data = resp.json()
                results = []
                # Include quick answer if available
                if data.get("answer"):
                    results.append({
                        "title": "Tavily AI Summary",
                        "url": "https://tavily.com",
                        "snippet": data["answer"],
                        "source": "AI Summary"
                    })
                for item in data.get("results", []):
                    results.append({
                        "title": item.get("title", "Notice"),
                        "url": item.get("url", "#"),
                        "snippet": item.get("content", "")[:250] + "...",
                        "source": item.get("url", "Web")
                    })
                return results
    except Exception as e:
        print(f"Tavily search error: {e}")
    return []
