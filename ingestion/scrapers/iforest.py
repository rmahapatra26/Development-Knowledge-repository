import re
from datetime import datetime

import cloudscraper

ORGANIZATION_SLUG = "iforest"
API_URL = "https://iforest.global/wp-json/wp/v2/cpt_report"


def _strip_html(html):
    text = re.sub("<[^>]+>", " ", html or "")
    text = text.replace("&#8217;", "'").replace("&#8220;", '"').replace("&#8221;", '"').replace("&amp;", "&")
    return re.sub(r"\s+", " ", text).strip()


def scrape(pages=2, per_page=30):
    scraper = cloudscraper.create_scraper()
    results = []

    for page in range(1, pages + 1):
        resp = scraper.get(API_URL, params={"per_page": per_page, "page": page}, timeout=30)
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
                    "document_type_name": "Report",
                    "abstract": abstract,
                }
            )

    return results
