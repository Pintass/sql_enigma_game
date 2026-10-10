from io import BytesIO

from flask import flash, redirect, render_template, request, send_file, session, url_for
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

@web_ui.route("/admin")
def admin():
    if not session.get("user"):
        return redirect(url_for("auth.login"))

    if session.get("role") != "SUPERVISEUR":
        return redirect(url_for("web_ui.home"))

    users_info = core.get_all_player_dashboard()

    return render_template("admin_panel.html", users_info=users_info)


@web_ui.route("/admin/exporter_bdd", methods=["POST"])
def export_bdd():
    if not session.get("user"):
        return redirect(url_for("auth.login"))

    if session.get("role") != "SUPERVISEUR":
        return redirect(url_for("web_ui.home"))

    json_data = core.export_game_data_to_json(filepath=None)
    return send_file(
        BytesIO(json_data.encode("utf-8")),
        mimetype="application/json",
        as_attachment=True,
        download_name="bdd_dossier404.json",
    )

@web_ui.route("/admin/exporter_resultats", methods=["POST"])
def export_results():
    if not session.get("user"):
        return redirect(url_for("auth.login"))

    if session.get("role") != "SUPERVISEUR":
        return redirect(url_for("web_ui.home"))

    csv_data = core.export_ranking_table_to_csv(filepath=None)
    return send_file(
        BytesIO(csv_data.encode("utf-8-sig")),
        mimetype="text/csv; charset=utf-8",
        as_attachment=True,
        download_name="resultats_dossier404.csv",
    )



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


@web_ui.route("/admin/reset_comptes", methods=["POST"])
def reset_comptes():
    if not session.get("user"):
        return redirect(url_for("auth.login"))

    if session.get("role") != "SUPERVISEUR":
        return redirect(url_for("web_ui.home"))

    core.reset_game()
    flash("Base de données des comptes réinitialisée avec succès.", "success")
    return redirect(url_for("web_ui.admin"))


@web_ui.route("/admin/bonus/<team_name>", methods=["POST"])
def give_bonus(team_name):
    if not session.get("user"):
        return redirect(url_for("auth.login"))

    if team_name == os.getenv("USERNAME_ADMIN", "admin_user"):
        flash(f"Il est impossible de d'offrir des points au compte admin par défaut !", "error")
        return redirect(url_for("web_ui.home"))

    if session.get("role") != "SUPERVISEUR":
        return redirect(url_for("web_ui.home"))

    core.give_five_bonus_points(team_name)
    flash(f"Bonus appliqué pour l'équipe {team_name} .", "success")
    return redirect(url_for("web_ui.admin"))

@web_ui.route("/admin/malus/<team_name>", methods=["POST"])
def give_malus(team_name):
    if not session.get("user"):
        return redirect(url_for("auth.login"))

    if team_name == os.getenv("USERNAME_ADMIN", "admin_user"):
        flash("Il est impossible de retirer des points au compte admin par défaut !", "error")
        return redirect(url_for("web_ui.home"))

    if session.get("role") != "SUPERVISEUR":
        return redirect(url_for("web_ui.home"))

    team = next(
        (user for user in core.get_all_player_dashboard() if user["player_id"] == team_name),
        None,
    )
    if team is None:
        flash("Équipe introuvable.", "error")
        return redirect(url_for("web_ui.admin"))
    if team["total_score"] < 5:
        flash("Le score de l'équipe ne peut pas descendre sous 0.", "error")
        return redirect(url_for("web_ui.admin"))

    core.penalize_five_bonus_points(team_name)
    flash(f"Malus appliqué pour l'équipe {team_name} .", "success")
    return redirect(url_for("web_ui.admin"))
