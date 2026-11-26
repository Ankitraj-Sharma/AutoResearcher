import re
import logging
import requests
from bs4 import BeautifulSoup
from typing import Optional
from app.config import SCRAPE_TIMEOUT_SECONDS, MAX_BODY_CHARS_PER_PAGE

logger = logging.getLogger(__name__)

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
)

class ContentScraper:
    def __init__(self, timeout: int = SCRAPE_TIMEOUT_SECONDS, max_chars: int = MAX_BODY_CHARS_PER_PAGE):
        self.timeout = timeout
        self.max_chars = max_chars
        self.headers = {
            "User-Agent": USER_AGENT,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.5",
        }

    def scrape(self, url: str) -> str:
        """
        Fetch web page content, parse DOM, strip boilerplate, and return clean text.
        """
        if not url or not url.startswith("http"):
            return ""

        try:
            response = requests.get(
                url,
                headers=self.headers,
                timeout=self.timeout,
                allow_redirects=True
            )
            if response.status_code != 200:
                logger.debug(f"Failed to fetch {url}, status code: {response.status_code}")
                return ""

            # Check content type
            content_type = response.headers.get("Content-Type", "")
            if "text/html" not in content_type and "text/plain" not in content_type:
                return ""

            soup = BeautifulSoup(response.text, "html.parser")

            # Remove unwanted tags
            for unwanted in soup(["script", "style", "nav", "footer", "header", "aside", "noscript", "svg", "form", "button"]):
                unwanted.decompose()

            # Prefer article, main, or content containers if available
            target_element = soup.find("article") or soup.find("main") or soup.find("div", class_=re.compile(r"(content|article|post|body)", re.I)) or soup.body

            if not target_element:
                return ""

            raw_text = target_element.get_text(separator="\n")
            
            # Normalize whitespace
            lines = [line.strip() for line in raw_text.splitlines() if line.strip()]
            cleaned_text = "\n".join(lines)
            
            # Limit character length
            if len(cleaned_text) > self.max_chars:
                cleaned_text = cleaned_text[:self.max_chars] + "\n...[truncated]"

            return cleaned_text

        except Exception as e:
            logger.debug(f"Scraping error for {url}: {e}")
            return ""
