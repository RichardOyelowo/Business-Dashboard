import os
from flask import Flask, g, render_template, session
from app.extensions import db, migrate, mail
from app.auth import register_auth
from app.routes import register_routes
from app.config import DevelopmentConfig, ProductionConfig
from app.models import User


def create_app():
    app = Flask(__name__)

    env = os.environ.get("FLASK_ENV", "development")

    if env == "production":
        app.config.from_object(ProductionConfig)
    else:
        app.config.from_object(DevelopmentConfig)

    db.init_app(app)
    mail.init_app(app)
    migrate.init_app(app, db)

    register_routes(app)
    register_auth(app)

    @app.before_request
    def activate_current_user():
        user_id = session.get("user_id")
        g.user = db.session.get(User, user_id) if user_id else None

    @app.context_processor
    def inject_user():
        return {"current_user": getattr(g, "user", None)}

    # Static files are cached for hours by browsers and the CDN. A hash of the
    # stylesheets in the query string makes a changed file a new URL.
    import hashlib
    from pathlib import Path

    digest = hashlib.sha1()
    for name in ("tokens.css", "styles.css"):
        digest.update(Path(app.static_folder, name).read_bytes())
    app.config["ASSET_VERSION"] = digest.hexdigest()[:12]

    @app.context_processor
    def inject_asset_version():
        return {"asset_version": app.config["ASSET_VERSION"]}

    @app.after_request
    def security_headers(response):
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        response.headers.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
        if env == "production":
            response.headers.setdefault(
                "Strict-Transport-Security", "max-age=31536000; includeSubDomains"
            )
        return response

    @app.errorhandler(404)
    def not_found(error):
        return render_template("error.html", code=404, message="There is no page at that address."), 404

    @app.errorhandler(500)
    def server_error(error):
        db.session.rollback()
        return render_template("error.html", code=500, message="Something went wrong on our side. Try again in a moment."), 500

    return app
