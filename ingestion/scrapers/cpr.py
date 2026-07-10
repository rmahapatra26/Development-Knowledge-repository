from datetime import datetime

import cloudscraper
from bs4 import BeautifulSoup

ORGANIZATION_SLUG = "cpr"
LISTING_PAGES = [
    ("https://cprindia.org/briefsreports/", "Report"),
    ("https://cprindia.org/working-papers/", "Working paper"),
]


def _scrape_page(scraper, url, doc_type_name):
    resp = scraper.get(url, timeout=30)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")

    results = []
    for article in soup.select("article"):
        link = article.select_one("h2.entry-title a, h1.entry-title a")
        if not link:
            continue

        title = link.get_text(strip=True)
        source_url = link.get("href", "")

        time_el = article.select_one("time.entry-date")
        published_date = None
        if time_el and time_el.get("datetime"):
            try:
                published_date = datetime.fromisoformat(time_el["datetime"]).date()
            except ValueError:
                pass

        abstract_el = article.select_one(".entry-content p")
        abstract = abstract_el.get_text(strip=True) if abstract_el else None

        results.append(
            {
                "title": title,
                "source_url": source_url,
                "published_date": published_date,
                "document_type_name": doc_type_name,
                "abstract": abstract,
            }
        )

    return results


def scrape():
    scraper = cloudscraper.create_scraper()
    results = []
    for url, doc_type_name in LISTING_PAGES:
        results.extend(_scrape_page(scraper, url, doc_type_name))
    return results
