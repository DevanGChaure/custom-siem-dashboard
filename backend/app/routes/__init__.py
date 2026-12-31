"""
__init__.py

Blueprint registration for the Flask application

register_blueprints mounts route blueprints under the /v1 API prefix.
Called by the application factory during startup. Only logs_bp is
registered for now; uncomment the remaining blueprints as each route
module is implemented.

Key exports:
  API_PREFIX - shared version prefix ("/v1")
  register_blueprints - registers route blueprints on the Flask app
"""

from flask import Flask

API_PREFIX = "/v1"


def register_blueprints(app: Flask) -> None:
    """
    Register route blueprints under the API version prefix
    """
    from app.routes.admin import admin_bp
    from app.routes.auth import auth_bp
    from app.routes.logs import logs_bp

    app.register_blueprint(auth_bp, url_prefix=f"{API_PREFIX}/auth")
    app.register_blueprint(admin_bp, url_prefix=f"{API_PREFIX}/admin")
    app.register_blueprint(logs_bp, url_prefix=f"{API_PREFIX}/logs")

    # Enable as the remaining route modules are implemented:
    # from app.routes.dashboard import dashboard_bp
    # from app.routes.alerts import alerts_bp
    # from app.routes.rules import rules_bp
    # from app.routes.scenarios import scenarios_bp
    #
    # app.register_blueprint(dashboard_bp, url_prefix=f"{API_PREFIX}/dashboard")
    # app.register_blueprint(alerts_bp, url_prefix=f"{API_PREFIX}/alerts")
    # app.register_blueprint(rules_bp, url_prefix=f"{API_PREFIX}/rules")
    # app.register_blueprint(scenarios_bp, url_prefix=f"{API_PREFIX}/scenarios")
