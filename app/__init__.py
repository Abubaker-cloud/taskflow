from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from prometheus_flask_exporter import PrometheusMetrics

from app.config import Config

db = SQLAlchemy()
migrate = Migrate()


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object(Config)

    if test_config:
        app.config.update(test_config)

    # Initialize database and migrations
    db.init_app(app)
    migrate.init_app(app, db)

    # Initialize Prometheus metrics
    PrometheusMetrics(app)

    from app.models import Task
    from app.routes import main

    app.register_blueprint(main)

    return app
