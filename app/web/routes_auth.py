import logging
import os
from dotenv import load_dotenv
from flask import Flask, flash, render_template, request, redirect, Blueprint, session, url_for
from werkzeug.security import generate_password_hash, check_password_hash
from app.core import service as core
#from core import service as core

web_ui = Blueprint("web_ui", __name__)
auth_bp = Blueprint("auth", __name__)

user_roles = {
    "admin_user": "admin",
    "simple_user": "user"
}

ENIGMES = core.load_puzzles()

CREATORS = [
    "Gabriel Chifflet",
    "Nourâne Athoumani",
    "Daniel Rodrigues Amorim",
]

CSS_FILES = {
    "public": "style.css",
    "iut": "police_style.css",
}


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    
    core.create_player_account("test", "test", player_status = 'ACTIF', player_type = 'PARTICIPANT')
    core.create_player_account(os.getenv("USERNAME_ADMIN", "admin_user"), os.getenv("PASSWORD_ADMIN", "test"), player_status = 'ACTIF', player_type = 'SUPERVISEUR')
    
    

    if request.method == "POST":
        username = request.form.get("team_name")
        password = request.form.get("password")

        conn = core.connect_player(username, password)
        player_type = core.get_player_dashboard(username).get("type", "PARTICIPANT")

        if conn.get('success'):
            session["user"] = username
            session["role"] = player_type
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

    user_info = core.get_player_dashboard(session["user"])

    return render_template("home.html", enigmes=user_info.get("puzzles", []), creators=CREATORS, user_info=user_info, data_enigmes=ENIGMES)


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

    from . import routes_admin, routes_game

    app.register_blueprint(auth_bp, url_prefix="/")
    app.register_blueprint(web_ui, url_prefix="/")

    return app