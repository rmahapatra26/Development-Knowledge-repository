import re
from datetime import datetime

import cloudscraper

ORGANIZATION_SLUG = "csep"
SITE_ROOT = "https://csep.org"
POST_TYPES = [
    ("reports", "Report"),
    ("working-paper", "Working paper"),
    ("policy-brief", "Policy brief"),
]


def _strip_html(html):
    text = re.sub("<[^>]+>", " ", html or "")
    text = text.replace("&#8217;", "'").replace("&#8220;", '"').replace("&#8221;", '"').replace("&amp;", "&")
    return re.sub(r"\s+", " ", text).strip()


def _scrape_type(scraper, post_type, doc_type_name, pages, per_page):
    results = []
    for page in range(1, pages + 1):
        resp = scraper.get(
            f"{SITE_ROOT}/wp-json/wp/v2/{post_type}", params={"per_page": per_page, "page": page}, timeout=30
        )
        if resp.status_code != 200:
            break
        items = resp.json()
        if not items:
            break

        for item in items:
            title = _strip_html(item.get("title", {}).get("rendered", ""))
            source_url = item.get("link")
            if not title or not source_url:
                continue

            published_date = None
            try:
                published_date = datetime.fromisoformat(item.get("date", "")).date()
            except ValueError:
                pass

            abstract = _strip_html(item.get("excerpt", {}).get("rendered", "")) or None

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


def scrape(pages=2, per_page=30):
    scraper = cloudscraper.create_scraper()
    results = []
    for post_type, doc_type_name in POST_TYPES:
        results.extend(_scrape_type(scraper, post_type, doc_type_name, pages, per_page))
    return results
