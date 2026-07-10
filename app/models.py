from datetime import datetime

from .extensions import db

LICENSE_TYPES = [
    "unknown",
    "all_rights_reserved",
    "cc_by",
    "cc_by_nc",
    "cc_by_nc_sa",
    "no_copyright",
    "permission_granted",
]

document_sectors = db.Table(
    "document_sectors",
    db.Column("document_id", db.Integer, db.ForeignKey("document.id"), primary_key=True),
    db.Column("sector_id", db.Integer, db.ForeignKey("sector.id"), primary_key=True),
)

document_tags = db.Table(
    "document_tags",
    db.Column("document_id", db.Integer, db.ForeignKey("document.id"), primary_key=True),
    db.Column("tag_id", db.Integer, db.ForeignKey("tag.id"), primary_key=True),
)


class Organization(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), unique=True, nullable=False)
    slug = db.Column(db.String(200), unique=True, nullable=False)
    website = db.Column(db.String(300))
    description = db.Column(db.Text)

    documents = db.relationship("Document", back_populates="organization", lazy="dynamic")

    def __repr__(self):
        return self.name


class Sector(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    slug = db.Column(db.String(100), unique=True, nullable=False)

    def __repr__(self):
        return self.name


class DocumentType(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    slug = db.Column(db.String(100), unique=True, nullable=False)

    def __repr__(self):
        return self.name


class Tag(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    slug = db.Column(db.String(100), unique=True, nullable=False)

    def __repr__(self):
        return self.name


class Document(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(500), nullable=False)
    abstract = db.Column(db.Text)
    source_url = db.Column(db.String(1000), nullable=False)
    published_date = db.Column(db.Date)

    organization_id = db.Column(db.Integer, db.ForeignKey("organization.id"), nullable=False)
    document_type_id = db.Column(db.Integer, db.ForeignKey("document_type.id"))

    license_type = db.Column(db.String(50), default="unknown", nullable=False)
    permission_notes = db.Column(db.Text)

    is_published = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    organization = db.relationship("Organization", back_populates="documents")
    document_type = db.relationship("DocumentType")
    sectors = db.relationship("Sector", secondary=document_sectors, backref="documents")
    tags = db.relationship("Tag", secondary=document_tags, backref="documents")

    def __repr__(self):
        return self.title
