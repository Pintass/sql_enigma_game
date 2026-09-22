from flask import redirect, render_template, request, session, url_for

from .routes_auth import ENIGMES, web_ui

@web_ui.route("/enigme/<id_enigme>", methods=["GET"])
def enigme(id_enigme):
    if not session.get("user"):
        return redirect(url_for("auth.login"))

    enigme_data = next((item for item in ENIGMES if item["id"] == id_enigme), None)
    if enigme_data is None:
        return redirect(url_for("web_ui.home"))

    attempts = session.get("attempts", {})
    queries = session.get("queries", {})
    query_results = session.get("query_results", {})
    answer_feedback = session.pop("answer_feedback", "")

    return render_template(
        "enigme.html",
        enigme=enigme_data,
        attempts=attempts.get(id_enigme, 0),
        queries=queries.get(id_enigme, 0),
        query_result=query_results.get(id_enigme, ""),
        answer_feedback=answer_feedback,
    )


@web_ui.route("/enigme/<id_enigme>/reponse", methods=["POST"])
def submit_answer(id_enigme):
    if not session.get("user"):
        return redirect(url_for("auth.login"))

    if not any(item["id"] == id_enigme for item in ENIGMES):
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

    if not any(item["id"] == id_enigme for item in ENIGMES):
        return redirect(url_for("web_ui.home"))

    queries = session.get("queries", {})
    queries[id_enigme] = queries.get(id_enigme, 0) + 1
    session["queries"] = queries

    query_text = request.form.get("query", "").strip()

    #Resultat de la requete sql
    query_results = session.get("query_results", {})
    query_results[id_enigme] = (
        f"Résultat de la requête : « {query_text} »"
        if query_text
        else "Aucune requête renseignée."
    )
    session["query_results"] = query_results
    return redirect(url_for("web_ui.enigme", id_enigme=id_enigme))


    