import getpass

import click
from flask import Flask, render_template, request, url_for

from .config import INSTANCE_DIR, Config
from .extensions import csrf, db, login_manager


def create_app(config_class=None):
    app = Flask(__name__, instance_path=str(INSTANCE_DIR))
    app.config.from_object(config_class or Config)
    if app.config.get("BEHIND_PROXY"):
        from werkzeug.middleware.proxy_fix import ProxyFix
        app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)
    if not app.config.get("SECRET_KEY"):
        raise RuntimeError("SECRET_KEY is missing. Put it in the .env file (see .env.example).")

    INSTANCE_DIR.mkdir(exist_ok=True)
    app.config["UPLOAD_FOLDER"].mkdir(parents=True, exist_ok=True)

    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)

    from .models import Admin

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(Admin, int(user_id))

    from .admin.routes import bp as admin_bp
    from .public.routes import bp as public_bp
    app.register_blueprint(public_bp)
    app.register_blueprint(admin_bp, url_prefix="/admin")

    from .utils import business_schema, get_settings, maps_place_url, wa_link, wa_phone

    @app.context_processor
    def inject_site():
        site = get_settings()

        def upload_url(path):
            return url_for("static", filename="uploads/" + path, _external=True) if path else None

        return {
            "site": site,
            "wa": lambda text=None: wa_link(wa_phone(site["whatsapp_number"]), text if text is not None else site["whatsapp_greeting"]),
            "maps_place_url": maps_place_url(site),
            "business_schema": lambda: business_schema(
                site, url_for("public.index", _external=True),
                logo_url=upload_url(site.get("logo_image")), photo_url=upload_url(site.get("hero_image"))),
        }

    from .utils import to_ist, wa_phone
    app.jinja_env.filters["ist"] = to_ist
    app.jinja_env.filters["wa_phone"] = wa_phone

    @app.after_request
    def security_headers(resp):
        resp.headers.setdefault("X-Content-Type-Options", "nosniff")
        resp.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
        resp.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        if request.path.startswith("/admin"):
            resp.headers["X-Robots-Tag"] = "noindex, nofollow"  # keep the admin panel out of Google
        return resp

    @app.errorhandler(404)
    def not_found(e):
        return render_template("public/error.html", code=404,
                               message="Sorry, we couldn't find that page."), 404

    @app.errorhandler(413)
    def too_large(e):
        return render_template("public/error.html", code=413,
                               message="That photo is too large. Please use a photo smaller than 10 MB."), 413

    @app.errorhandler(500)
    def server_error(e):
        return render_template("public/error.html", code=500,
                               message="Something went wrong. Please try again, or call or WhatsApp us."), 500

    register_commands(app)
    return app


def register_commands(app):
    from .models import Admin
    from .seed import seed_content

    @app.cli.command("setup")
    def setup():
        """Create the database tables and add the starting website content."""
        db.create_all()
        added = seed_content()
        click.echo(f"Database ready. Starting items added: {added}.")

    @app.cli.command("create-admin")
    def create_admin():
        """Create the owner's admin login (asks for username and password)."""
        db.create_all()
        username = click.prompt("Choose a username").strip()
        if Admin.query.filter_by(username=username).first():
            click.echo("That username already exists. Use 'reset-password' instead.")
            return
        pw = _ask_password()
        if pw is None:
            return
        admin = Admin(username=username)
        admin.set_password(pw)
        db.session.add(admin)
        db.session.commit()
        click.echo(f"Admin '{username}' created. You can now log in at /admin")

    @app.cli.command("reset-password")
    def reset_password():
        """Set a new password for an existing admin (if the password is forgotten)."""
        username = click.prompt("Username").strip()
        admin = Admin.query.filter_by(username=username).first()
        if not admin:
            click.echo("No admin with that username.")
            return
        pw = _ask_password()
        if pw is None:
            return
        admin.set_password(pw)
        db.session.commit()
        click.echo("Password changed.")


def _ask_password():
    pw = getpass.getpass("Choose a password (at least 10 characters; typing is hidden): ")
    if len(pw) < 10:
        click.echo("Password too short. Please try again with at least 10 characters.")
        return None
    if getpass.getpass("Type the password again: ") != pw:
        click.echo("The two passwords do not match. Please try again.")
        return None
    return pw
