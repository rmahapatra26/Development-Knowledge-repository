import os

from flask import Flask

from config import Config
from .extensions import db


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    os.makedirs(os.path.join(app.root_path, "..", "instance"), exist_ok=True)

    db.init_app(app)

    from .routes import bp as main_bp
    app.register_blueprint(main_bp)

    from .admin import init_admin
    init_admin(app)

    return app
