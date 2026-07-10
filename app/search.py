from sqlalchemy import or_

from .models import Document, Organization, Sector, DocumentType


def search_documents(q=None, organization_slug=None, sector_slug=None, document_type_slug=None, year=None):
    query = Document.query.filter_by(is_published=True)

    if q:
        like = f"%{q}%"
        query = query.filter(or_(Document.title.ilike(like), Document.abstract.ilike(like)))

    if organization_slug:
        query = query.join(Organization).filter(Organization.slug == organization_slug)

    if sector_slug:
        query = query.join(Document.sectors).filter(Sector.slug == sector_slug)

    if document_type_slug:
        query = query.join(DocumentType).filter(DocumentType.slug == document_type_slug)

    if year:
        query = query.filter(db_year_matches(Document.published_date, year))

    return query.order_by(Document.published_date.desc().nullslast()).distinct()


def db_year_matches(column, year):
    from sqlalchemy import extract

    return extract("year", column) == int(year)
