"""
__init__.py

Flask application factory

Creates and configures the Flask app by wiring up CORS, MongoDB,
Redis, error handlers, rate limiting, blueprints, and the /health
endpoint. Engine startup, consumer groups, CLI registration, and
other blueprints are deferred until those modules are implemented.

Connects to:
  extensions.py - init_mongo, init_redis
  core/errors.py - register_error_handlers
  core/rate_limiting.py - init_limiter
  routes/__init__.py - register_blueprints
"""

from flask import Flask
from flask_cors import CORS

from app.config import settings


def create_app() -> Flask:
    """
    Application factory that wires up extensions and blueprints
    """
    app = Flask(__name__)
    app.config.from_mapping(
        MONGO_URI=settings.MONGO_URI,
        MONGO_DB=settings.MONGO_DB,
        REDIS_URL=settings.REDIS_URL,
        SECRET_KEY=settings.SECRET_KEY,
        DEBUG=settings.DEBUG,
    )

    CORS(app, origins=settings.CORS_ORIGINS)

    from app.extensions import init_mongo, init_redis
    init_mongo(app)
    init_redis(app)

    from app.core.errors import register_error_handlers
    register_error_handlers(app)

    from app.core.rate_limiting import init_limiter
    init_limiter(app)

    from app.routes import register_blueprints
    register_blueprints(app)

    from app.cli import register_cli
    register_cli(app)

    @app.get("/health")
    def health() -> str:
        return "1"

    return app
