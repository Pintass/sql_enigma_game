import logging
import os
from dotenv import load_dotenv
from flask import Flask, flash, render_template, request, redirect, Blueprint, session, url_for
from werkzeug.security import generate_password_hash, check_password_hash
from app.core import service as core
#from core import service as core

web_ui = Blueprint("web_ui", __name__)
auth_bp = Blueprint("auth", __name__)

users = {
    "admin_user": generate_password_hash("test"),
    "simple_user": generate_password_hash("test")
}

user_roles = {
    "admin_user": "admin",
    "simple_user": "user"
}

CREATORS = [
    "Gabriel Chifflet",
    "Nourâne Athoumani",
    "Daniel Rodrigues Amorim",
]

ENIGMES = core.load_puzzles()
CSS_FILES = {
    "public": "style.css",
    "iut": "police_style.css",
}


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("team_name")
        password = request.form.get("password")

        if username in users and check_password_hash(users.get(username), password):
            session["user"] = username
            session["role"] = user_roles.get(username, "user")
            flash("Connexion réussie.", "success")
            return redirect(url_for("web_ui.home"))

        flash("Identifiants incorrects.", "error")

    return render_template("login.html")


@auth_bp.route("/logout", methods=["POST"])
def logout():
    session.clear()
    flash("Vous avez été déconnecté.", "info")
    return redirect(url_for("auth.login"))


@web_ui.route("/")
def home():
    if not session.get("user"):
        return redirect(url_for("auth.login"))

    # user_info = core.get_player_dashboard(session.get("user")) #lien avec le core
    user_info = {
        "player_id": "EQUIPE ALPHA",
        "total_score": 67,
        "puzzles": [{}, {}, {}, {}, {}, {}],
    }

    return render_template("home.html", enigmes=ENIGMES.values(), creators=CREATORS, user_info=user_info)


def run_web():
    app = create_app()
    app.run(debug=True, port=5001)


def create_app():
    load_dotenv()
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.getenv("WEB_SECRET_KEY", "dev-secret-key")
    css_mode = os.getenv("CSS_MODE", "public").strip().lower()
    if css_mode not in CSS_FILES:
        raise ValueError("CSS_MODE doit valoir 'public' ou 'iut'.")
    app.config["CSS_MODE"] = css_mode

    @app.context_processor
    def inject_css_settings():
        return {
            "css_mode": app.config["CSS_MODE"],
            "css_file": CSS_FILES[app.config["CSS_MODE"]],
        }

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        handlers=[
            logging.FileHandler("dossier404.log"),
            logging.StreamHandler()
        ]
    )

    @app.errorhandler(500)
    def handle_internal_error(error):
        flash("Erreur interne du serveur", "error")
        logging.exception(error)
        return redirect(url_for("auth.login"))

    from . import routes_game

    app.register_blueprint(auth_bp, url_prefix="/")
    app.register_blueprint(web_ui, url_prefix="/")

    return app