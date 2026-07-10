import re
from datetime import date

import cloudscraper
from bs4 import BeautifulSoup

ORGANIZATION_SLUG = "niti-aayog"
SITE_ROOT = "https://www.niti.gov.in"
LISTING_PAGES = [
    (f"{SITE_ROOT}/publications/working-papers", "Working paper"),
    (f"{SITE_ROOT}/documents/reports", "Report"),
]


def _extract_year(text):
    match = re.search(r"\d{4}", text or "")
    return int(match.group()) if match else None


def _scrape_page(scraper, url, doc_type_name):
    resp = scraper.get(url, timeout=30)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")

    results = []
    for row in soup.select("tr"):
        title_cell = row.select_one("td.views-field-title")
        date_cell = row.select_one("td.views-field-field-publication-date-papers")
        link = row.select_one("td.views-field-field-report-upload a")
        if not title_cell or not link:
            continue

        title = title_cell.get_text(strip=True)
        if not title:
            continue

        href = link.get("href", "")
        if href.startswith("/"):
            href = SITE_ROOT + href

        year = _extract_year(date_cell.get_text(strip=True)) if date_cell else None
        published_date = date(year, 1, 1) if year else None

        results.append(
            {
                "title": title,
                "source_url": href,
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
