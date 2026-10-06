from flask import flash, redirect, render_template, request, session, url_for
from app.core import service as core
from .routes_auth import web_ui


@web_ui.route("/enigme/<id_enigme>", methods=["GET"])
def enigme(id_enigme):
    if not session.get("user"):
        return redirect(url_for("auth.login"))

    player_dashboard = core.get_player_dashboard(session.get("user"))
    enigme_data = next((item for item in player_dashboard.get("puzzles", []) if str(item["num"]) == id_enigme), None)
    if enigme_data is None:
        flash("Cette énigme est introuvable.", "error")
        return redirect(url_for("web_ui.home"))

    attempts = session.get("attempts", {})
    queries = session.get("queries", {})
    query_results = session.get("query_results", {})
    player_dashboard = core.get_player_dashboard(session.get("user"))
    puzzle_progress = next(
        (puzzle for puzzle in player_dashboard["puzzles"] if str(puzzle["num"]) == id_enigme),
        {},
    )
    answer_feedback = session.pop("answer_feedback", {})

    return render_template(
        "enigme.html",
        enigme=enigme_data,
        attempts=attempts.get(id_enigme, 0),
        queries=queries.get(id_enigme, 0),
        query_result=query_results.get(id_enigme, ""),
        indice_asked=puzzle_progress.get("hint_used", False),
        indice=enigme_data.get("hint", "Indice indisponible pour le moment."),
        answer_feedback=answer_feedback,
    )


@web_ui.route("/enigme/<id_enigme>/reponse", methods=["POST"])
def submit_answer(id_enigme):
    if not session.get("user"):
        return redirect(url_for("auth.login"))

    if not any(
        str(item["num"]) == id_enigme
        for item in core.get_player_dashboard(session.get("user")).get("puzzles", [])
    ):
        return redirect(url_for("web_ui.home"))

    attempts = session.get("attempts", {})
    attempts[id_enigme] = attempts.get(id_enigme, 0) + 1
    session["attempts"] = attempts

    answer_map = core.submit_puzzle_answer(
        player_id=session["user"],
        puzzle_id=f"question_{id_enigme}",
        user_answer=request.form.get("answer", "").strip(),
    )

    if answer_map["is_correct"]:
        flash(f"Le dossier est désormais archivé, bien joué Inspecteur ! {answer_map['points_awarded']} points obtenus", "success")
        return redirect(url_for("web_ui.home"))

    session["answer_feedback"] = answer_map
    return redirect(url_for("web_ui.enigme", id_enigme=id_enigme))


@web_ui.route("/enigme/<id_enigme>/requete", methods=["POST"])
def submit_query(id_enigme):
    if not session.get("user"):
        return redirect(url_for("auth.login"))

    if not any(
        str(item["num"]) == id_enigme
        for item in core.get_player_dashboard(session.get("user")).get("puzzles", [])
    ):
        return redirect(url_for("web_ui.home"))

    queries = session.get("queries", {})
    queries[id_enigme] = queries.get(id_enigme, 0) + 1
    session["queries"] = queries

    query_text = request.form.get("query", "").strip()
    query_result = core.run_sandbox(query_text, session.get("user"))

    query_results = session.get("query_results", {})
    query_results[id_enigme] = query_result
    session["query_results"] = query_results
    return redirect(url_for("web_ui.enigme", id_enigme=id_enigme))



@web_ui.route("/enigme/<id_enigme>/indice", methods=["POST"])
def ask_indice(id_enigme):
    if not session.get("user"):
        return redirect(url_for("auth.login"))

    if not any(
        str(item["num"]) == id_enigme
        for item in core.get_player_dashboard(session.get("user")).get("puzzles", [])
    ):
        return redirect(url_for("web_ui.home"))

    player_dashboard = core.get_player_dashboard(session.get("user"))
    puzzle_progress = next(
        (puzzle for puzzle in player_dashboard["puzzles"] if str(puzzle["num"]) == id_enigme),
        {},
    )
    if puzzle_progress.get("hint_used", False):
        return redirect(url_for("web_ui.enigme", id_enigme=id_enigme))

    core.reveal_puzzle_hint(
        player_id=session["user"],
        puzzle_id=f"question_{id_enigme}",
    )
    return redirect(url_for("web_ui.enigme", id_enigme=id_enigme))




