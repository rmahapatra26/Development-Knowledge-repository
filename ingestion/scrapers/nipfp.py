import re
from datetime import datetime

import cloudscraper
from bs4 import BeautifulSoup

ORGANIZATION_SLUG = "nipfp"
SITE_ROOT = "https://www.nipfp.org.in"
LISTING_PAGES = [
    (f"{SITE_ROOT}/publication-index-page/working-paper-index-page/", "Working paper"),
    (f"{SITE_ROOT}/publication-index-page/policy-brief-index-page/", "Policy brief"),
]

MONTH_YEAR_RE = re.compile(
    r"(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?,?\s*(\d{4})"
)


def _scrape_page(scraper, url, doc_type_name):
    resp = scraper.get(url, timeout=30)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")

    results = []
    for card in soup.select("div.faculty"):
        title_el = card.select_one("h3")
        if not title_el:
            continue
        title = title_el.get_text(strip=True)
        if not title:
            continue

        pdf_link = card.find("a", href=lambda h: h and h.lower().endswith(".pdf"))
        if not pdf_link:
            continue
        href = pdf_link.get("href", "")
        if href.startswith("/"):
            href = SITE_ROOT + href

        card_text = card.get_text(" ", strip=True)
        published_date = None
        match = MONTH_YEAR_RE.search(card_text)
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
