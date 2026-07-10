from datetime import datetime

import cloudscraper
from bs4 import BeautifulSoup

ORGANIZATION_SLUG = "teri"
BASE_URL = "https://www.teriin.org/publications"
SITE_ROOT = "https://www.teriin.org"


def scrape():
    scraper = cloudscraper.create_scraper()
    resp = scraper.get(BASE_URL, timeout=30)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")

    results = []
    for card in soup.select(".view-content > .block--element.inline--block"):
        link = card.select_one("h3 a")
        if not link:
            continue

        title = link.get_text(strip=True)
        href = link.get("href", "")
        if href.startswith("/"):
            href = SITE_ROOT + href

        h5s = card.select("h5")
        doc_type = h5s[0].get_text(strip=True) if h5s else "Report"
        date_text = h5s[1].get_text(strip=True).lstrip("|").strip() if len(h5s) > 1 else ""

        published_date = None
        try:
            published_date = datetime.strptime(date_text, "%B %d, %Y").date()
        except ValueError:
            pass

        abstract_el = card.select_one("p")
        abstract = abstract_el.get_text(strip=True) if abstract_el else None

        results.append(
            {
                "title": title,
                "source_url": href,
                "published_date": published_date,
                "document_type_name": doc_type,
                "abstract": abstract,
            }
        )

    return results
