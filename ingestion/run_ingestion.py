"""Run all organization scrapers and save results as link-only Document rows."""
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import create_app
from app.extensions import db
from ingestion.utils import save_document
from ingestion.scrapers import ceew, teri, ncaer, cpr, orf

SCRAPERS = [ceew, teri, ncaer, cpr, orf]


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

            created_count = 0
            for item in items:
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
            print(f"  fetched {len(items)}, added {created_count} new")


if __name__ == "__main__":
    run()
