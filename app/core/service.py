from pathlib import Path

from .comparator import compare_answer
from .score_enigma import MAX_ERRORS, can_attempt, evaluate_answer
from .score_game import load_game_data, mark_hint_as_used, record_puzzle_submission
from sqlalchemy import text

from ..data.bdd_connexion import get_participant_engine, get_superviseur_engine
from ..sandboxes.sandbox import (
    SandboxSecurityError,
    SandboxTimeoutError,
    execute_sandbox_query,
)

JSON_SCORES_PATH = Path("game_session.json")
DB_ENGINE = get_participant_engine()
DB_SUPERVISOR = get_superviseur_engine()

def load_puzzles():
    """Charge toutes les énigmes depuis la table."""
    puzzles = {}
    query = text("""
        SELECT num, question, reponse, rq, indice, niveau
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
            }
    return puzzles


def get_player_dashboard(player_id):
    """Prépare les données pour afficher le dashboard du joueur."""
    puzzles = load_puzzles()
    game_state = load_game_data(JSON_SCORES_PATH)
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
        "puzzles": catalog,
    }

def get_all_player_dashboard():
    """Affiche le dashboard de l'ensemble des joueurs"""
    all_player_dashboard = []
    game_state = load_game_data(JSON_SCORES_PATH)
    player_data = game_state.get("players", {})
    for p in player_data:
        all_player_dashboard.append(get_player_dashboard(p))
    return all_player_dashboard

def run_sandbox(query, user):
    """Exécute une requête saisie par le joueur et retourne les informations obtenues."""
    try:
        res = execute_sandbox_query(DB_ENGINE, DB_SUPERVISOR, query, user, timeout_seconds=3.0)
        return {
            "success": True,
            "columns": res.columns,
            "rows": res.rows,
            "row_count": res.row_count,
            "truncated": res.truncated,
            "execution_time_ms": res.execution_time_ms,
            "error": None,
        }
    except (SandboxSecurityError, SandboxTimeoutError) as err:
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

    mark_hint_as_used(
        file_path=JSON_SCORES_PATH,
        player_id=player_id,
        puzzle_id=puzzle_id,
        difficulty=puzzle["difficulty"],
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

    game_state = load_game_data(JSON_SCORES_PATH)
    player_data = game_state.get("players", {}).get(player_id, {})
    existing = player_data.get("puzzles", {}).get(puzzle_id, {})

    errors_count = existing.get("errors_count", 0)

    if existing.get("solved"):
        return {"success": False, "message": "Cette énigme est déjà résolue."}
    if not can_attempt(errors_count):
        return {"success": False, "message": "Énigme verrouillée : nombre maximal d'erreurs atteint."}

    comp_result = compare_answer(user_answer, puzzle["expected_answer"])

    hint_already_used = existing.get("hint_used", False)
    
    score_res = evaluate_answer(
        difficulty=puzzle["difficulty"],
        errors_count=errors_count,
        is_correct=comp_result.is_correct,
        hint_used=hint_already_used
    )

    updated_data = record_puzzle_submission(
        file_path=JSON_SCORES_PATH,
        player_id=player_id,
        puzzle_id=puzzle_id,
        difficulty=puzzle["difficulty"],
        score_result=score_res,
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