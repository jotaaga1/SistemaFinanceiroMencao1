from flask import Flask, jsonify, render_template

from app.config import Config
from app.extensions import db, migrate
from app.routes.logs import logs_bp
from app.routes.reservations import reservations_bp
from app.routes.resources import resources_bp
from app.routes.resource_types import resource_types_bp
from app.routes.users import users_bp


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    migrate.init_app(app, db)

    app.register_blueprint(users_bp, url_prefix="/users")
    app.register_blueprint(resource_types_bp, url_prefix="/resource-types")
    app.register_blueprint(resources_bp, url_prefix="/resources")
    app.register_blueprint(reservations_bp, url_prefix="/reservations")
    app.register_blueprint(logs_bp, url_prefix="/logs")

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.get("/api/health")
    def health_check():
        return jsonify({"message": "API de Reservas rodando"}), 200

    return app
