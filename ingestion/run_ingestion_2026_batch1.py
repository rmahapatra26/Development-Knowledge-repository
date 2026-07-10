"""Run batch 1 of new organizations, keeping only documents published in 2026."""
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import create_app
from app.extensions import db
from ingestion.utils import save_document
from ingestion.scrapers import niti_aayog, icrier, ieg, ris

SCRAPERS = [niti_aayog, icrier, ieg, ris]
YEAR_FILTER = 2026


def run():
    app = create_app()
    with app.app_context():
        for module in SCRAPERS:
            org_slug = module.ORGANIZATION_SLUG
            print(f"--- {org_slug} ---")
            try:
                items = module.scrape()
            except Exception as exc:
                print(f"  FAILED to scrape {org_slug}: {exc}")
                continue

            in_2026 = [
                item for item in items
                if item.get("published_date") and item["published_date"].year == YEAR_FILTER
            ]

            created_count = 0
            for item in in_2026:
                try:
                    _, created = save_document(
                        organization_slug=org_slug,
                        title=item["title"],
                        source_url=item["source_url"],
                        published_date=item.get("published_date"),
                        document_type_name=item.get("document_type_name"),
                        abstract=item.get("abstract"),
                    )
                    if created:
                        created_count += 1
                except Exception as exc:
                    print(f"  skipped 1 item: {exc}")

            db.session.commit()
            print(f"  fetched {len(items)} total, {len(in_2026)} from 2026, added {created_count} new")


if __name__ == "__main__":
    run()
