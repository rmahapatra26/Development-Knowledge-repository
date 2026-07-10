from datetime import datetime

import cloudscraper
from bs4 import BeautifulSoup

ORGANIZATION_SLUG = "orf"
LISTING_PAGES = [
    ("https://www.orfonline.org/content-type/issue-briefs", "Issue brief"),
    ("https://www.orfonline.org/content-type/special-reports", "Report"),
    ("https://www.orfonline.org/content-type/occasional-paper", "Occasional paper"),
]


def _scrape_page(scraper, url, doc_type_name):
    resp = scraper.get(url, timeout=30)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")

    results = []
    for heading in soup.select("h3.heading_h3"):
        link = heading.find_parent("a")
        row = heading.find_parent("div", class_="row")
        if not link or not row:
            continue

        title = heading.get_text(strip=True)
        source_url = link.get("href", "")

        date_el = row.select_one(".show_date")
        published_date = None
        if date_el:
            try:
                published_date = datetime.strptime(date_el.get_text(strip=True), "%b %d, %Y").date()
            except ValueError:
                pass

        results.append(
            {
                "title": title,
                "source_url": source_url,
                "published_date": published_date,
                "document_type_name": doc_type_name,
                "abstract": None,
            }
        )

    return results


def scrape():
    scraper = cloudscraper.create_scraper()
    results = []
    for url, doc_type_name in LISTING_PAGES:
        results.extend(_scrape_page(scraper, url, doc_type_name))
    return results
