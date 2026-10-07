from flask import redirect, render_template, request, session, url_for, flash
from app.core import service as core
from .routes_auth import web_ui
import os

@web_ui.route("/classement")
def ranking_table():
    if not session.get("user"):
        return redirect(url_for("auth.login"))

    if session.get("role") != "SUPERVISEUR":
        return redirect(url_for("web_ui.home"))

    users_info = core.get_all_player_dashboard()
    user_info = core.get_player_dashboard(session["user"])

    return render_template("ranking.html", users_info=users_info, current_user_infos=user_info)

@web_ui.route("/admin", methods=["GET", "POST"])
def admin():
    
    if not session.get("user"):
        return redirect(url_for("auth.login"))

    if session.get("role") != "SUPERVISEUR":
        return redirect(url_for("web_ui.home"))

    if request.method == "POST" and request.form.get("score") is not None:
        team_name = request.form.get("teamName", "").strip()
        try:
            score = max(0, int(request.form["score"]))
        except (TypeError, ValueError):
            return redirect(url_for("web_ui.admin"))

        score_overrides = session.get("admin_score_overrides", {})
        score_overrides[team_name] = score
        session["admin_score_overrides"] = score_overrides
        return redirect(url_for("web_ui.admin"))

    users_info = core.get_all_player_dashboard()

    score_overrides = session.get("admin_score_overrides", {})
    for team in users_info:
        if team["player_id"] in score_overrides:
            team["total_score"] = score_overrides[team["player_id"]]


    return render_template("admin_panel.html", users_info=users_info)


@web_ui.route("/admin/ajouter_equipe", methods=["POST"])
def add_team():
    if not session.get("user"):
        return redirect(url_for("auth.login"))

    if session.get("role") != "SUPERVISEUR":
        return redirect(url_for("web_ui.home"))

    team_name = request.form.get("teamName", "").strip()
    password = request.form.get("password", "")
    core.create_player_account(team_name, password)
    flash("Équipe ajoutée avec succès.", "success")
    return redirect(url_for("web_ui.admin"))

@web_ui.route("/admin/supprimer_equipe/<team_name>", methods=["POST"])
def delete_team(team_name):
    if not session.get("user"):
        return redirect(url_for("auth.login"))

    if team_name == os.getenv("USERNAME_ADMIN", "admin_user"):
        flash(f"Il est impossible de supprimer le compte admin par défaut !", "error")
        return redirect(url_for("web_ui.home"))

    if session.get("role") != "SUPERVISEUR":
        return redirect(url_for("web_ui.home"))

    core.remove_player_account(team_name)
    flash(f"Équipe {team_name} supprimée avec succès.", "success")
    return redirect(url_for("web_ui.admin"))


@web_ui.route("/admin/reset_accounts", methods=["POST"])
def reset_accounts():
    if not session.get("user"):
        return redirect(url_for("auth.login"))

    if session.get("role") != "SUPERVISEUR":
        return redirect(url_for("web_ui.home"))

    core.reset_game()
    flash("Base de données des comptes réinitialisée avec succès.", "success")
    return redirect(url_for("web_ui.admin"))
    
