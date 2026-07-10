from datetime import datetime

import cloudscraper
from bs4 import BeautifulSoup

ORGANIZATION_SLUG = "ceew"
BASE_URL = "https://www.ceew.in/publications"


def scrape():
    scraper = cloudscraper.create_scraper()
    resp = scraper.get(BASE_URL, timeout=30)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")

    results = []
    seen_urls = set()

    for date_el in soup.select(".globleDate"):
        container = date_el
        link = None
        for _ in range(4):
            container = container.parent
            if container is None:
                break
            link = container.find("a", href=lambda h: h and "/publications/" in h)
            if link:
                break
        if not link:
            continue

        source_url = link["href"]
        if source_url in seen_urls:
            continue
        seen_urls.add(source_url)

        title = link.get_text(" ", strip=True)
        if not title:
            continue

        raw = date_el.get_text(strip=True)
        parts = [p.strip() for p in raw.split("|")]
        month_year = parts[0] if parts else ""
        doc_type = parts[1] if len(parts) > 1 else "Report"

        published_date = None
        try:
            published_date = datetime.strptime(month_year, "%B %Y").date()
        except ValueError:
            pass

        results.append(
            {
                "title": title,
                "source_url": source_url,
                "published_date": published_date,
                "document_type_name": doc_type,
                "abstract": None,
            }
        )

    return results
