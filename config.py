import os

from dotenv import load_dotenv

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-change-me")

    # DATABASE_URL must be set in the environment, e.g.:
    #   postgresql+psycopg2://user:password@host:5432/knowledge_repo
    # Falls back to a local SQLite file only when unset (local dev convenience).
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL", f"sqlite:///{os.path.join(BASE_DIR, 'instance', 'repository.db')}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
