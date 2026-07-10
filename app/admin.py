from flask_admin import Admin
from flask_admin.contrib.sqla import ModelView

from .extensions import db
from .models import Organization, Sector, DocumentType, Tag, Document, LICENSE_TYPES


class DocumentView(ModelView):
    column_list = ("title", "organization", "document_type", "license_type", "published_date", "is_published")
    column_searchable_list = ("title", "abstract")
    column_filters = ("organization", "license_type", "is_published", "published_date")
    form_columns = (
        "title",
        "abstract",
        "source_url",
        "published_date",
        "organization",
        "document_type",
        "sectors",
        "tags",
        "license_type",
        "permission_notes",
        "is_published",
    )
    form_choices = {"license_type": [(v, v) for v in LICENSE_TYPES]}
    page_size = 50


class OrganizationView(ModelView):
    column_list = ("name", "slug", "website")
    form_columns = ("name", "slug", "website", "description")


class SimpleTaxonomyView(ModelView):
    column_list = ("name", "slug")
    form_columns = ("name", "slug")


def init_admin(app):
    admin = Admin(app, name="Knowledge repository admin", template_mode="bootstrap4")
    admin.add_view(DocumentView(Document, db.session, name="Documents"))
    admin.add_view(OrganizationView(Organization, db.session, name="Organizations"))
    admin.add_view(SimpleTaxonomyView(Sector, db.session, name="Sectors"))
    admin.add_view(SimpleTaxonomyView(DocumentType, db.session, name="Document types"))
    admin.add_view(SimpleTaxonomyView(Tag, db.session, name="Tags"))
    return admin
