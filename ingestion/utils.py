import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from slugify import slugify

from app.extensions import db
from app.models import Organization, Sector, DocumentType, Tag, Document

SECTOR_KEYWORDS = {
    "Agriculture": ["agricultur", "farm", "crop", "irrigation", "food security", "livestock"],
    "Climate": ["climate", "emission", "carbon", "net zero", "cop2", "adaptation", "mitigation", "unfccc"],
    "Energy": ["energy", "solar", "power", "electric", "renewable", "grid", "battery", "coal", "lpg", "gas-based"],
    "Water": ["water ", "irrigation", "river", "groundwater"],
    "Environment": ["environment", "biodiversity", "pollution", "waste", "ecosystem", "forest"],
    "Economy": ["economic", "economy", "gdp", "trade", "finance", "fiscal", "income", "poverty", "logistics cost"],
    "Governance": ["governance", "policy", "regulation", "public administration", "panchayat", "welfare"],
    "Urban development": ["urban", "city", "cities", "municipal", "housing"],
}


def guess_sectors(text):
    text_lower = (text or "").lower()
    matched = []
    for sector_name, keywords in SECTOR_KEYWORDS.items():
        if any(kw in text_lower for kw in keywords):
            matched.append(sector_name)
    return matched


def get_or_create_sector(name):
    slug = slugify(name)
    sector = Sector.query.filter_by(slug=slug).first()
    if not sector:
        sector = Sector(name=name, slug=slug)
        db.session.add(sector)
        db.session.flush()
    return sector


def get_or_create_document_type(name):
    slug = slugify(name)
    doc_type = DocumentType.query.filter_by(slug=slug).first()
    if not doc_type:
        doc_type = DocumentType(name=name, slug=slug)
        db.session.add(doc_type)
        db.session.flush()
    return doc_type


def get_organization(slug):
    org = Organization.query.filter_by(slug=slug).first()
    if not org:
        raise ValueError(f"Organization '{slug}' not found. Run seed_taxonomy.py first.")
    return org


def save_document(organization_slug, title, source_url, published_date, document_type_name, abstract=None):
    """Insert a document if its source_url isn't already indexed. Returns (document, created)."""
    existing = Document.query.filter_by(source_url=source_url).first()
    if existing:
        return existing, False

    organization = get_organization(organization_slug)
    document_type = get_or_create_document_type(document_type_name) if document_type_name else None

    document = Document(
        title=title.strip(),
        abstract=(abstract or "").strip() or None,
        source_url=source_url,
        published_date=published_date,
        organization=organization,
        document_type=document_type,
        license_type="unknown",
    )
    db.session.add(document)

    for sector_name in guess_sectors(f"{title} {abstract or ''}"):
        document.sectors.append(get_or_create_sector(sector_name))

    db.session.flush()
    return document, True
