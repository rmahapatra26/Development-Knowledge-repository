"""Pre-populate organizations, sectors, and document types before running ingestion."""
from slugify import slugify

from app import create_app
from app.extensions import db
from app.models import Organization, Sector, DocumentType

ORGANIZATIONS = [
    ("CEEW", "https://www.ceew.in", "Council on Energy, Environment and Water"),
    ("TERI", "https://www.teriin.org", "The Energy and Resources Institute"),
    ("NCAER", "https://www.ncaer.org", "National Council of Applied Economic Research"),
    ("CPR", "https://cprindia.org", "Centre for Policy Research"),
    ("ORF", "https://www.orfonline.org", "Observer Research Foundation"),
    ("NITI Aayog", "https://www.niti.gov.in", "National Institution for Transforming India"),
    ("ICRIER", "https://icrier.org", "Indian Council for Research on International Economic Relations"),
    ("IEG", "https://iegindia.org", "Institute of Economic Growth"),
    ("RIS", "https://www.ris.org.in", "Research and Information System for Developing Countries"),
    ("CSTEP", "https://www.cstep.in", "Centre for Study of Science, Technology and Policy"),
    ("CSEP", "https://csep.org", "Centre for Social and Economic Progress"),
    ("iFOREST", "https://iforest.global", "International Forum for Environment, Sustainability and Technology"),
    ("IFMR LEAD", "https://www.ifmrlead.org", "IFMR LEAD"),
    ("FAS", "https://fas.org.in", "Foundation for Agrarian Studies"),
    ("NIPFP", "https://www.nipfp.org.in", "National Institute of Public Finance and Policy"),
    ("NLS", "https://www.nls.ac.in", "National Law School of India University"),
]

SECTORS = [
    "Agriculture", "Climate", "Energy", "Water", "Environment",
    "Economy", "Governance", "Urban development",
]

DOCUMENT_TYPES = [
    "Working paper", "Policy brief", "Report", "Issue brief", "Discussion paper",
]


def run():
    app = create_app()
    with app.app_context():
        db.create_all()

        for name, website, description in ORGANIZATIONS:
            slug = slugify(name)
            if not Organization.query.filter_by(slug=slug).first():
                db.session.add(Organization(name=name, slug=slug, website=website, description=description))

        for name in SECTORS:
            slug = slugify(name)
            if not Sector.query.filter_by(slug=slug).first():
                db.session.add(Sector(name=name, slug=slug))

        for name in DOCUMENT_TYPES:
            slug = slugify(name)
            if not DocumentType.query.filter_by(slug=slug).first():
                db.session.add(DocumentType(name=name, slug=slug))

        db.session.commit()
        print("Taxonomy seeded.")


if __name__ == "__main__":
    run()
