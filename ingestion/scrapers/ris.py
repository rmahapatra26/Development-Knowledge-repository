import re
from datetime import datetime

import cloudscraper
from bs4 import BeautifulSoup

ORGANIZATION_SLUG = "ris"
SITE_ROOT = "https://www.ris.org.in"
BASE_URL = f"{SITE_ROOT}/en/discussion-papers"

MONTH_YEAR_RE = re.compile(
    r"(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?,?\s*(\d{4})"
)


def scrape():
    scraper = cloudscraper.create_scraper()
    resp = scraper.get(BASE_URL, timeout=30)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")

    results = []
    seen_urls = set()

    for link in soup.select('a[href*="/en/discussion-papers/"]'):
        title = link.get_text(strip=True)
        if not title:
            continue

        href = link.get("href", "")
        if href.startswith("/"):
            href = SITE_ROOT + href
        if href in seen_urls or href == BASE_URL:
            continue
        seen_urls.add(href)

        container = link.find_parent("li") or link.parent
        container_text = container.get_text(" ", strip=True) if container else ""

        published_date = None
        match = MONTH_YEAR_RE.search(container_text)
        if match:
            try:
                published_date = datetime.strptime(f"{match.group(1)} {match.group(2)}", "%b %Y").date()
            except ValueError:
                pass

        results.append(
            {
                "title": title,
                "source_url": href,
                "published_date": published_date,
                "document_type_name": "Discussion paper",
                "abstract": None,
            }
        )

    return results
