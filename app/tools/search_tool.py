import time
import logging
import warnings
from typing import List, Dict, Any

# Suppress renaming runtime warning
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    try:
        from ddgs import DDGS
    except ImportError:
        from duckduckgo_search import DDGS

from app.config import MAX_SEARCH_RESULTS_PER_QUERY

logger = logging.getLogger(__name__)

class WebSearchTool:
    def __init__(self, max_results: int = MAX_SEARCH_RESULTS_PER_QUERY):
        self.max_results = max_results

    def search(self, query: str, max_results: int = None) -> List[Dict[str, str]]:
        """
        Execute web search for a given query and return a list of sources.
        Returns:
            List of dicts: [{"title": ..., "url": ..., "snippet": ...}]
        """
        limit = max_results or self.max_results
        cleaned_query = query.strip()
        
        # Strip redundant quote wrappings if present
        if cleaned_query.startswith('"') and cleaned_query.endswith('"') and len(cleaned_query) > 50:
            cleaned_query = cleaned_query[1:-1]

        results = []
        # Attempt primary search with up to 2 retries
        for attempt in range(2):
            try:
                with DDGS() as ddgs:
                    raw_results = list(ddgs.text(cleaned_query, max_results=limit))
                    for item in raw_results:
                        url = item.get("href") or item.get("link") or ""
                        title = item.get("title") or "Untitled Source"
                        snippet = item.get("body") or item.get("snippet") or ""
                        if url:
                            results.append({
                                "title": title,
                                "url": url,
                                "snippet": snippet
                            })
                    if results:
                        break
            except Exception as e:
                logger.warning(f"Search attempt {attempt+1} failed for '{cleaned_query}': {e}")
                time.sleep(1)

        # Fallback if specific search yielded nothing
        if not results:
            logger.info(f"Fallback search triggered for query: {cleaned_query}")
            try:
                simplified_query = " ".join(cleaned_query.split()[:5])
                with DDGS() as ddgs:
                    raw_results = list(ddgs.text(simplified_query, max_results=limit))
                    for item in raw_results:
                        url = item.get("href") or item.get("link") or ""
                        title = item.get("title") or "Untitled Source"
                        snippet = item.get("body") or item.get("snippet") or ""
                        if url:
                            results.append({
                                "title": title,
                                "url": url,
                                "snippet": snippet
                            })
            except Exception as e:
                logger.error(f"Fallback search also failed: {e}")

        return results
