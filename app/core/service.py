import csv
import io
import json
import sys
from dataclasses import asdict, is_dataclass
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))
from data import bdd_connexion
from sandboxes import sandbox
from sqlalchemy import text
from werkzeug.security import check_password_hash, generate_password_hash

from core.comparator import compare_answer
from core.score_enigma import MAX_ERRORS, can_attempt, evaluate_answer
from core.score_game import (
    account_is_desactivated,
    add_player_bonus,
    load_game_data_from_db,
    mark_hint_as_used,
    record_puzzle_submission,
    remove_player_bonus,
)

DB_ENGINE = bdd_connexion.get_participant_engine()
DB_SUPERVISOR = bdd_connexion.get_superviseur_engine()

def load_puzzles():
    """Charge toutes les énigmes depuis la table."""
    puzzles = {}
    query = text("""
        SELECT num, question, reponse, rq, indice, niveau, entete, titre
        FROM questions
        ORDER BY num ASC
    """)
    with DB_SUPERVISOR.connect() as conn:
        result = conn.execute(query)
        for row in result:
            puzzle_id = f"question_{row.num}"
            puzzles[puzzle_id] = {
                "num": row.num,
                "question": row.question,
                "expected_answer": row.reponse,
                "solution_query": row.rq,
                "hint": row.indice,
                "difficulty": row.niveau.lower(),
                "entete": row.entete,
                "title": row.titre,
            }
    return puzzles


def get_player_dashboard(player_id):
    """Prépare les données pour afficher le dashboard du joueur."""
    puzzles = load_puzzles()
    game_state = load_game_data_from_db(DB_SUPERVISOR)
    player_data = game_state.get("players", {}).get(player_id, {})
    player_puzzles = player_data.get("puzzles", {})

    catalog = []
    for p_id, p_data in puzzles.items():
        entry = player_puzzles.get(p_id, {})
        errors = entry.get("errors_count", 0)
        solved = entry.get("solved", False)
        locked = not can_attempt(errors) or solved

        catalog.append({
            "puzzle_id": p_id,
            "num": p_data["num"],
            "difficulty": p_data["difficulty"],
            "question": p_data["question"],
            "hint": p_data["hint"],
            "solved": solved,
            "locked": locked,
            "errors_count": errors,
            "remaining_attempts": max(0, MAX_ERRORS - errors),
            "points_awarded": entry.get("points_awarded", 0),
            "hint_used": entry.get("hint_used", False),
        })

    return {
        "player_id": player_id,
        "total_score": player_data.get("total_score", 0),
        "type": player_data.get("type", "PARTICIPANT"),
        "hardcore_resolved": player_data.get("hardcore_resolved", False),
        "puzzles": catalog,
    }

def get_all_player_dashboard():
    """Affiche le dashboard de l'ensemble des joueurs."""
    puzzles = load_puzzles()
    game_state = load_game_data_from_db(DB_SUPERVISOR)
    players = game_state.get("players", {})

    all_player_dashboard = []
    for player_id, player_data in players.items():
        player_puzzles = player_data.get("puzzles", {})
        catalog = []

        for p_id, p_data in puzzles.items():
            entry = player_puzzles.get(p_id, {})
            errors = entry.get("errors_count", 0)
            solved = entry.get("solved", False)
            locked = not can_attempt(errors) or solved

            catalog.append({
                "puzzle_id": p_id,
                "num": p_data["num"],
                "difficulty": p_data["difficulty"],
                "question": p_data["question"],
                "hint": p_data["hint"],
                "solved": solved,
                "locked": locked,
                "errors_count": errors,
                "remaining_attempts": max(0, MAX_ERRORS - errors),
                "points_awarded": entry.get("points_awarded", 0),
            })

        all_player_dashboard.append({
            "player_id": player_id,
            "total_score": player_data.get("total_score", 0),
            "type": player_data.get("type", "PARTICIPANT"),
            "hardcore_resolved": player_data.get("hardcore_resolved", False),
            "puzzles": catalog,
        })

    return all_player_dashboard

def run_sandbox(query, user):
    """Exécute une requête saisie par le joueur et retourne les informations obtenues."""
    if account_is_desactivated(DB_SUPERVISOR, user):
        return {
            "success": False,
            "columns": [],
            "rows": [],
            "row_count": 0,
            "truncated": False,
            "execution_time_ms": 0.0, 
            "error": "Compte désactivé. Merci de contacter un administrateur."
            }
    try:
        res = sandbox.execute_sandbox_query(DB_ENGINE, DB_SUPERVISOR, query, user, timeout_seconds=3.0)
        return {
            "success": True,
            "columns": res.columns,
            "rows": res.rows,
            "row_count": res.row_count,
            "truncated": res.truncated,
            "execution_time_ms": res.execution_time_ms,
            "error": None,
        }
    except (sandbox.SandboxSecurityError, sandbox.SandboxTimeoutError, sandbox.SandboxSyntaxError) as err:
        return {
            "success": False,
            "columns": [],
            "rows": [],
            "row_count": 0,
            "truncated": False,
            "execution_time_ms": 0.0,
            "error": str(err),
        }

def reveal_puzzle_hint(player_id, puzzle_id):
    """Débloque l'indice et applique la pénalité."""
    puzzles = load_puzzles()
    puzzle = puzzles.get(puzzle_id)
    if not puzzle:
        return {"success": False, "message": "Énigme introuvable."}
    if account_is_desactivated(DB_SUPERVISOR, player_id):
        return {"success": False, "message": "Compte désactivé. Merci de contacter un administrateur."}
    
    mark_hint_as_used(
        DB_SUPERVISOR,
        player_id=player_id,
        puzzle_id=puzzle_id,
    )

    return {
        "success": True,
        "penalty_applied": 1,
    }

def submit_puzzle_answer(player_id, puzzle_id, user_answer):
    """Traite la validation d'une réponse soumise depuis la partie graphique."""
    puzzles = load_puzzles()
    puzzle = puzzles.get(puzzle_id)
    if not puzzle:
        return {"success": False, "message": "Énigme introuvable."}

    game_state = load_game_data_from_db(DB_SUPERVISOR)    
    player_data = game_state.get("players", {}).get(player_id, {})
    existing = player_data.get("puzzles", {}).get(puzzle_id, {})

    errors_count = existing.get("errors_count", 0)

    if existing.get("solved"):
        return {"success": False, "is_correct": False, "message": "Cette énigme est déjà résolue."}
    if not can_attempt(errors_count):
        return {"success": False, "is_correct": False, "message": "Énigme verrouillée : nombre maximal d'erreurs atteint."}
    if account_is_desactivated(DB_SUPERVISOR, player_id):
        return {"success": False, "is_correct": False, "message": "Compte désactivé. Merci de contacter un administrateur."}

    comp_result = compare_answer(user_answer, puzzle["expected_answer"])

    hint_already_used = existing.get("hint_used", False)
    
    score_res = evaluate_answer(
        difficulty=puzzle["difficulty"],
        errors_count=errors_count,
        is_correct=comp_result.is_correct,
        hint_used=hint_already_used
    )

    updated_data = record_puzzle_submission(
        DB_SUPERVISOR,
        player_id=player_id,
        puzzle_id=puzzle_id,
        is_solved=comp_result.is_correct,
    )

    return {
        "success": True,
        "is_correct": comp_result.is_correct,
        "message": comp_result.message,
        "points_awarded": score_res.points_awarded,
        "potential_points": score_res.potential_points,
        "errors_count": score_res.errors_count,
        "is_locked": score_res.is_locked,
        "total_score": updated_data["players"][player_id]["total_score"],
    }

def load_all_player_ids():
    """Récupère tous les identifiants de joueurs participants existants en base."""
    query = text("""
        SELECT nom 
        FROM groupes
        WHERE type = 'PARTICIPANT'
        ORDER BY nom ASC
    """)
    with DB_SUPERVISOR.connect() as conn:
        result = conn.execute(query)
        return [row.nom for row in result]

def create_player_account(player_id, player_password, player_status = 'ACTIF', player_type = 'PARTICIPANT'):
    """Crée un compte dans la BD"""
    stmt1 = text("SELECT nom FROM groupes WHERE nom = :player_name")
    with DB_SUPERVISOR.begin() as conn:
        res = conn.scalar(stmt1, {"player_name": player_id})
        if res is not None:
            return f"Le compte {player_id} existe déjà."
    stmt2 = text("INSERT INTO groupes (nom, mdp, statut, type) VALUES (:name, :password, :status, :type)")
    with DB_SUPERVISOR.begin() as conn:
        conn.execute(
            stmt2, 
            {"name": player_id, "password": generate_password_hash(player_password), "status": player_status, "type": player_type},
            )
    
    return f"Compte du joueur {player_id} créé avec succès !"

def remove_player_account(player_id):
    """Supprime un compte de la base de donnée."""
    stmt = text("DELETE FROM groupes WHERE nom = :player_name")
    with DB_SUPERVISOR.begin() as conn:
        conn.execute(
            stmt, {"player_name": player_id}
        )

    return f"Compte du joueur {player_id} supprimé."

def desactivate_player_account(player_id):
    """Passe le statut d'un compte à supprimer en 'INACTIF'."""
    stmt = text("UPDATE groupes SET statut = :status WHERE nom = :player_name")
    with DB_SUPERVISOR.begin() as conn:
        conn.execute(
            stmt, {"status": 'INACTIF', "player_name": player_id}
        )

    return f"Compte du joueur {player_id} désactivé."    

def get_players_resolved_hardcore():
    """Retourne une liste de tout les joueurs ayant résolu l'enigme hardcore."""
    game_state = load_game_data_from_db(DB_SUPERVISOR)
    players = game_state.get("players", {})
    
    return [player_id for player_id, data in players.items() if data.get("hardcore_resolved") is True]

def connect_player(player_id, player_password):
    """Permet de vérifier que le mot de passe renseigné par le joueur correspond à celui présent dans la base."""
    query = text("SELECT mdp FROM groupes WHERE nom = :player_name")
    with DB_SUPERVISOR.begin() as conn:
        res = conn.scalar(query, {"player_name": player_id})
    if res is None or not check_password_hash(res, player_password):
        return {
            "success" : False, 
            "message": "Identifiants incorrects."
            }
    else:
        return {
            "success" : True, 
            "message": "Connexion réussie."
            }

def give_five_bonus_points(player_id):
    """Accorde 5 points bonus au joueur."""
    nouveau_bonus = add_player_bonus(DB_SUPERVISOR, player_id, points=5)
    return {
        "success": True,
        "player_id": player_id,
        "bonus": nouveau_bonus,
        "message": f"5 points accordés à {player_id}"
    }

def penalize_five_bonus_points(player_id):
    """Retire 5 points bonus au joueur."""
    nouveau_bonus = remove_player_bonus(DB_SUPERVISOR, player_id, points=5)
    return {
        "success": True,
        "player_id": player_id,
        "bonus": nouveau_bonus,
        "message": f"5 points retirés à {player_id}"
    }

def reset_game():
    """Réinitialise le jeu en supprimant tout les comptes (PARTICIPANT)"""
    stmt = text("DELETE FROM groupes WHERE type = :player_type")
    with DB_SUPERVISOR.begin() as conn:
        conn.execute(
            stmt, {"player_type": 'PARTICIPANT'}
        )

    return "TOUT les comptes (participants) ont été supprimé."

def default_json_serializer(donnee):
    """Convertit les types non sérialisables par défaut en JSON."""
    if isinstance(donnee, (datetime, date)):
        return donnee.isoformat()
    if isinstance(donnee, Decimal):
        return float(donnee)
    if is_dataclass(donnee):
        return asdict(donnee)
    raise TypeError(f"Type {type(donnee)} non sérialisable en JSON")

def export_game_data_to_json(filepath="app/enigma_game.json", indent = 4):
    """Récupère les données de get_all_player_dashboard() et les formate en JSON."""
    data = get_all_player_dashboard()

    json_data = json.dumps(data, ensure_ascii=False, indent=indent, default=default_json_serializer)

    if filepath:
        path = Path(filepath)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json_data, encoding="utf-8")

    return json_data

def export_ranking_table_to_csv(filepath="app/ranking_table.csv"):
    """Récupère les données de get_all_player_dashboard() et les formate en CSV."""
    data = get_all_player_dashboard()

    for rank, joueur in enumerate(data, start=1):
        puzzles_solved = sum(1 for p in joueur.get("puzzles", []) if p.get("solved"))
        joueur.pop("puzzles", None)
        joueur.pop("type", None)
        joueur["rank"] = rank
        joueur["puzzles_solved"] = puzzles_solved

    # Convertir les données en format CSV
    csv_data = io.StringIO()
    writer = csv.DictWriter(csv_data, fieldnames=data[0].keys() if data else [])
    writer.writeheader()
    writer.writerows(data)

    if filepath:
        path = Path(filepath)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(csv_data.getvalue(), encoding="utf-8")

    return csv_data.getvalue()