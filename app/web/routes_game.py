from flask import redirect, render_template, request, session, url_for
from app.core import service as core
from .routes_auth import ENIGMES, web_ui
from app.data.for_connexion import insertion_groupe


@web_ui.route("/enigme/<id_enigme>", methods=["GET"])
def enigme(id_enigme):
    if not session.get("user"):
        return redirect(url_for("auth.login"))

    enigme_data = next((item for item in ENIGMES.values() if str(item["num"]) == id_enigme), None)
    if enigme_data is None:
        return redirect(url_for("web_ui.home"))

    attempts = session.get("attempts", {})
    queries = session.get("queries", {})
    query_results = session.get("query_results", {})
    player_dashboard = core.get_player_dashboard(session.get("user"))
    puzzle_progress = next(
        (puzzle for puzzle in player_dashboard["puzzles"] if str(puzzle["num"]) == id_enigme),
        {},
    )
    answer_feedback = session.pop("answer_feedback", "")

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

    if not any(str(item["num"]) == id_enigme for item in ENIGMES.values()):
        return redirect(url_for("web_ui.home"))

    attempts = session.get("attempts", {})
    attempts[id_enigme] = attempts.get(id_enigme, 0) + 1
    session["attempts"] = attempts

    #Demander au core la réponse, qui sera donnée dans answer_feedback
    session["answer_feedback"] = "Réponse enregistrée mais eronnée. Votre enquête continue !"
    return redirect(url_for("web_ui.enigme", id_enigme=id_enigme))


@web_ui.route("/enigme/<id_enigme>/requete", methods=["POST"])
def submit_query(id_enigme):
    if not session.get("user"):
        return redirect(url_for("auth.login"))

    if not any(str(item["num"]) == id_enigme for item in ENIGMES.values()):
        return redirect(url_for("web_ui.home"))

    queries = session.get("queries", {})
    queries[id_enigme] = queries.get(id_enigme, 0) + 1
    session["queries"] = queries

    query_text = request.form.get("query", "").strip()
    query_result = core.run_sandbox(query_text, session.get("user"))

    #Resultat de la requete sql
    
    query_results = session.get("query_results", {})
    query_results[id_enigme] = (
        f"Résultat de la requête : « {query_result} »"
        if query_result
        else "Aucune requête renseignée."
    )
    session["query_results"] = query_results
    return redirect(url_for("web_ui.enigme", id_enigme=id_enigme))

@web_ui.route("/enigme/<id_enigme>/indice", methods=["POST"])
def ask_indice(id_enigme):
    if not session.get("user"):
        return redirect(url_for("auth.login"))

    if not any(str(item["num"]) == id_enigme for item in ENIGMES.values()):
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




@web_ui.route("/classement")
def ranking_table():
    if not session.get("user"):
        return redirect(url_for("auth.login"))

    if session.get("role") != "admin":
        return redirect(url_for("web_ui.home"))

    users_info = core.get_all_player_dashboard()
    user_info = {
        "player_id": "EQUIPE ALPHA",
        "total_score": 67,
        "puzzles": [{}, {}, {}, {}, {}, {}],
    }


    return render_template("ranking.html", users_info=users_info, current_user_infos=user_info)

@web_ui.route("/admin", methods=["GET", "POST"])
def admin():
    if not session.get("user"):
        return redirect(url_for("auth.login"))

    if session.get("role") != "admin":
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
    users_info = [{
        "player_id": "EQUIPE ALPHA",
        "total_score": 67,
        "puzzles": [{}, {}, {}, {}, {}, {}],
    }, 
    {
        "player_id": "EQUIPE BETA",
        "total_score": 54,
        "puzzles": [{}, {}, {}, {}, {}, {}],
    }, 
    
    {
        "player_id": "EQUIPE GAMMA",
        "total_score": 45,
        "puzzles": [{}, {}, {}, {}, {}, {}],
    },
    
    {
        "player_id": "EQUIPE DELTA",
        "total_score": 30,
        "puzzles": [{}, {}, {}, {}, {}, {}],
    },
    {
        "player_id": "EQUIPE EPSILON",
        "total_score": 20,
        "puzzles": [{}, {}, {}, {}, {}, {}],
    },
    
    {
        "player_id": "EQUIPE ZETA",
        "total_score": 10,
        "puzzles": [{}, {}, {}, {}, {}, {}],
    },
    
    {
        "player_id": "EQUIPE ETA",
        "total_score": 5,
        "puzzles": [{}, {}, {}, {}, {}, {}],
    },
    
    {
        "player_id": "EQUIPE THETA",
        "total_score": 2,
        "puzzles": [{}, {}, {}, {}, {}, {}],
    },
    
    {
        "player_id": "EQUIPE IOTA",
        "total_score": 1,
        "puzzles": [{}, {}, {}, {}, {}, {}],
    },
    
    {
        "player_id": "EQUIPE KAPPA",
        "total_score": 0,
        "puzzles": [{}, {}, {}, {}, {}, {}],
    },
    
    {
        "player_id": "EQUIPE LAMBDA",
        "total_score": 0,
        "puzzles": [{}, {}, {}, {}, {}, {}],
    },
    
    {
        "player_id": "EQUIPE MU",
        "total_score": 0,
        "puzzles": [{}, {}, {}, {}, {}, {}],
    },
    
    {
        "player_id": "EQUIPE NU",
        "total_score": 0,
        "puzzles": [{}, {}, {}, {}, {}, {}],
    },
    
    {
        "player_id": "EQUIPE XI",
        "total_score": 0,
        "puzzles": [{}, {}, {}, {}, {}, {}],
    },
    
    {
        "player_id": "EQUIPE OMICRON",
        "total_score": 0,
        "puzzles": [{}, {}, {}, {}, {}, {}],
    },
    
    {
        "player_id": "EQUIPE PI",
        "total_score": 0,
        "puzzles": [{}, {}, {}, {}, {}, {}],
    },
    
    {
        "player_id": "EQUIPE RHO",
        "total_score": 0,
        "puzzles": [{}, {}, {}, {}, {}, {}],
    },
    
    {
        "player_id": "EQUIPE SIGMA",
        "total_score": 0,
        "puzzles": [{}, {}, {}, {}, {}, {}],
    },
    
    {
        "player_id": "EQUIPE TAU",
        "total_score": 0,
        "puzzles": [{}, {}, {}, {}, {}, {}],
    },
    
    {
        "player_id": "EQUIPE UPSILON",
        "total_score": 0,
        "puzzles": [{}, {}, {}, {}, {}, {}],
    },
    
    {
        "player_id": "EQUIPE PHI",
        "total_score": 0,
        "puzzles": [{}, {}, {}, {}, {}, {}],
    },
    
    {
        "player_id": "EQUIPE CHI",
        "total_score": 0,
        "puzzles": [{}, {}, {}, {}, {}, {}],
    },
    ]

    score_overrides = session.get("admin_score_overrides", {})
    for team in users_info:
        if team["player_id"] in score_overrides:
            team["total_score"] = score_overrides[team["player_id"]]


    return render_template("admin_panel.html", users_info=users_info)


