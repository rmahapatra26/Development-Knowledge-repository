from flask import Blueprint, render_template, request

from .models import Organization, Sector, DocumentType, Document
from .search import search_documents

bp = Blueprint("main", __name__)


@bp.route("/")
def index():
    q = request.args.get("q", "").strip()
    organization_slug = request.args.get("org", "")
    sector_slug = request.args.get("sector", "")
    document_type_slug = request.args.get("type", "")
    year = request.args.get("year", "")

    query = search_documents(
        q=q or None,
        organization_slug=organization_slug or None,
        sector_slug=sector_slug or None,
        document_type_slug=document_type_slug or None,
        year=year or None,
    )
    total_count = query.count()
    results = query.limit(500).all()

    return render_template(
        "index.html",
        results=results,
        q=q,
        organizations=Organization.query.order_by(Organization.name).all(),
        sectors=Sector.query.order_by(Sector.name).all(),
        document_types=DocumentType.query.order_by(DocumentType.name).all(),
        selected_org=organization_slug,
        selected_sector=sector_slug,
        selected_type=document_type_slug,
        selected_year=year,
        result_count=total_count,
        shown_count=len(results),
    )


@bp.route("/document/<int:document_id>")
def document_detail(document_id):
    document = Document.query.get_or_404(document_id)
    related = (
        Document.query.filter(Document.organization_id == document.organization_id)
        .filter(Document.id != document.id)
        .filter_by(is_published=True)
        .limit(5)
        .all()
    )
    return render_template("document_detail.html", document=document, related=related)
