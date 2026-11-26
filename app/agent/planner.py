import json
import logging
from typing import List, Optional
from app.models import ResearchPlan, SubQuery
from app.config import DEFAULT_MODEL

logger = logging.getLogger(__name__)

class ResearchPlanner:
    def __init__(self, api_key: Optional[str] = None, model: str = DEFAULT_MODEL):
        self.api_key = api_key
        self.model = model

    def create_plan(self, topic: str, depth: str = "standard") -> ResearchPlan:
        """
        Decomposes a user topic into focused research sub-queries and dimensions.
        """
        target_count = 3 if depth == "standard" else 5

        if self.api_key:
            try:
                from google import genai
                client = genai.Client(api_key=self.api_key)
                
                prompt = f"""You are a Principal Research Director. Deconstruct this research topic into {target_count} precise, distinct search queries along different analytical angles.
Topic: "{topic}"
Depth: {depth}

Required JSON Output format:
[
  {{
    "query": "exact search engine query string",
    "dimension": "e.g. Market Size / Architecture / Competitors / Bottlenecks / Future Outlook",
    "rationale": "one sentence explaining what insight this will yield"
  }}
]
Respond ONLY with the raw JSON array. No markdown fences, no conversational prose."""

                response = client.models.generate_content(
                    model=self.model,
                    contents=prompt
                )
                raw_text = response.text.strip()
                # Clean markdown backticks if returned
                if raw_text.startswith("```"):
                    lines = raw_text.splitlines()
                    raw_text = "\n".join(lines[1:-1] if lines[-1].startswith("```") else lines[1:])

                data = json.loads(raw_text)
                sub_queries = [
                    SubQuery(
                        query=item.get("query", topic),
                        dimension=item.get("dimension", "General"),
                        rationale=item.get("rationale", "")
                    )
                    for item in data
                ]
                logger.info(f"Generated {len(sub_queries)} queries via Gemini planner.")
                return ResearchPlan(topic=topic, depth=depth, sub_queries=sub_queries)

            except Exception as e:
                logger.warning(f"Gemini planner failed ({e}). Falling back to algorithmic query generation.")

        # Heuristic Decomposition Fallback
        return self._heuristic_plan(topic, depth, target_count)

    def _heuristic_plan(self, topic: str, depth: str, count: int) -> ResearchPlan:
        clean_topic = topic.strip()
        templates = [
            ("Market Landscape", f"{clean_topic} market size growth CAGR trends", "Identify current market scale, key metrics, and adoption trajectory"),
            ("Key Competitors & Players", f"{clean_topic} top competitors leading companies market share", "Discover primary market players and competitive positioning"),
            ("Technical Architecture & Specs", f"{clean_topic} technology architecture specifications breakthroughs", "Uncover core technological specifications and technical advantages"),
            ("Challenges & Bottlenecks", f"{clean_topic} challenges bottlenecks limitations risks", "Examine critical operational, manufacturing, or technological roadblocks"),
            ("Future Outlook & Projections", f"{clean_topic} future roadmap 2026 2030 predictions", "Synthesize forward-looking strategic directions and projections")
        ]

        sub_queries = [
            SubQuery(dimension=dim, query=q, rationale=rat)
            for dim, q, rat in templates[:count]
        ]
        return ResearchPlan(topic=topic, depth=depth, sub_queries=sub_queries)
