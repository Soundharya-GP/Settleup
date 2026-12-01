from flask import Flask

from app.config import Config
from app.extensions import db
from app.routes.health import health_bp


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)

    # Import models so SQLAlchemy registers them before create_all() runs
    from app.models.user import User  # noqa: F401

    with app.app_context():
        db.create_all()

    app.register_blueprint(health_bp)

    return app
