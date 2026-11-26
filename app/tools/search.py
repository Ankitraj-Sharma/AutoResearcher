import time
import logging
from typing import List
from duckduckgo_search import DDGS
from app.agent.state import SearchResult
from app.config import Config

logger = logging.getLogger(__name__)

class SearchEngine:
    """Robust web search wrapper using DuckDuckGo."""
    
    def __init__(self, max_results: int = Config.MAX_RESULTS_PER_QUERY):
        self.max_results = max_results

    def search(self, query: str, max_results: int = None) -> List[SearchResult]:
        limit = max_results or self.max_results
        results: List[SearchResult] = []
        
        try:
            with DDGS() as ddgs:
                raw_results = list(ddgs.text(query, max_results=limit))
                for item in raw_results:
                    title = item.get("title", "").strip()
                    url = item.get("href", "").strip()
                    snippet = item.get("body", "").strip()
                    if url and (title or snippet):
                        results.append(SearchResult(
                            query=query,
                            title=title,
                            url=url,
                            snippet=snippet
                        ))
        except Exception as e:
            logger.warning(f"Search failed for '{query}': {e}. Retrying with backup...")
            try:
                time.sleep(1.0)
                with DDGS() as ddgs:
                    raw_results = list(ddgs.text(query, max_results=limit))
                    for item in raw_results:
                        results.append(SearchResult(
                            query=query,
                            title=item.get("title", "").strip(),
                            url=item.get("href", "").strip(),
                            snippet=item.get("body", "").strip()
                        ))
            except Exception as e2:
                logger.error(f"Backup search also failed for '{query}': {e2}")
                
        return results

    def batch_search(self, queries: List[str], max_results: int = None) -> List[SearchResult]:
        all_results: List[SearchResult] = []
        seen_urls = set()
        
        for q in queries:
            query_results = self.search(q, max_results=max_results)
            for res in query_results:
                if res.url not in seen_urls:
                    seen_urls.add(res.url)
                    all_results.append(res)
            time.sleep(0.5) # Gentle rate-limit pause
            
        return all_results
