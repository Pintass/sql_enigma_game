import json
import os
from pathlib import Path

from filelock import FileLock, Timeout
from score_enigma import ScoreResult

JSON_SCORES_PATH = Path("game_session.json")
LOCK_PATH = Path(JSON_SCORES_PATH).with_suffix(".lock")
lock = FileLock(LOCK_PATH, timeout=3.0)

def sync_game_session(file_path, db_player_ids, puzzle_ids):
    """Ajoute les nouveaux joueurs dans le JSON sans écraser ceux déjà présents (s'il y en a)."""
    path = Path(file_path)

    with lock:
        data = load_game_data(path)
        players = data.setdefault("players", {})
        has_changed = False

        for player_id in db_player_ids:
            if player_id not in players:
                players[player_id] = {
                    "total_score": 0,
                    "hardcore_resolved": False,
                    "puzzles": {},
                }
                has_changed = True

            player_puzzles = players[player_id].setdefault("puzzles", {})
            for p_id in puzzle_ids:
                if p_id not in player_puzzles:
                    player_puzzles[p_id] = {
                        "difficulty": None,
                        "solved": False,
                        "errors_count": 0,
                        "points_awarded": 0,
                        "hint_used": False,
                    }
                    has_changed = True

        if has_changed or not path.exists():
            save_game_data(path, data)

        return data
    
def load_game_data(file_path):
    """Charge le fichier JSON d'une partie ou l'initialise."""
    path = Path(file_path)
    if not path.exists():
        return {"game_id": path.stem, "players": {}}

    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return {"game_id": path.stem, "players": {}}


def save_game_data(file_path, data):
    """Sauvegarde les données de sorte à éviter toute corruption du JSON principal."""
    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    # Écriture dans un fichier temporaire pour ne pas risquer de corrompre le fichier principal
    temp_path = path.with_suffix(".tmp")
    with open(temp_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    os.replace(temp_path, path)


def calculate_player_total(player_puzzles):
    """Calcule le score total cumulé des énigmes réussies d'un joueur."""
    return sum(
        puzzle.get("points_awarded", 0)
        for puzzle in player_puzzles.values()
        if puzzle.get("solved", False)
    )


def record_puzzle_submission(
    file_path: str | Path,
    player_id: str,
    puzzle_id: str,
    difficulty: str,
    score_result: ScoreResult,
    is_solved: bool):
    """Enregistre le résultat d'une énigme pour un joueur et met à jour le total."""
    try:
        with lock:
            data = load_game_data(file_path)
            players = data.setdefault("players", {})
            player = players.setdefault(player_id, {"total_score": 0, "hardcore_resolved": False, "puzzles": {}})

            player["puzzles"][puzzle_id] = {
                "difficulty": difficulty,
                "solved": is_solved,
                "errors_count": score_result.errors_count,
                "points_awarded": score_result.points_awarded,
                "hint_used": score_result.hint_used
            }

            # Recalcul du total pour le joueur concerné
            player["total_score"] = calculate_player_total(player["puzzles"])

            save_game_data(file_path, data)
            return data
    except Timeout:
        raise RuntimeError("Impossible de sauvegarder : ressource occupée.")

def mark_hint_as_used(
    file_path,
    player_id,
    puzzle_id,
    difficulty,
):
    """Indique que l'indice d'une énigme a été révélé par le joueur."""
    try:
        with lock:
            data = load_game_data(file_path)
            players = data.setdefault("players", {})
            player = players.setdefault(player_id, {"total_score": 0, "hardcore_resolved": False, "puzzles": {}})

            puzzle_entry = player["puzzles"].setdefault(
                puzzle_id,
                {
                    "difficulty": difficulty,
                    "solved": False,
                    "errors_count": 0,
                    "points_awarded": 0,
                    "hint_used": False,
                },
            )

            puzzle_entry["hint_used"] = True
            save_game_data(file_path, data)
            return data
    except Timeout:
        raise RuntimeError("Impossible de débloquer l'indice : ressource occupée.")

def set_hardcore_resolved(file_path, player_id, resolved=True):
    """Met à jour le statut hardcore d'un joueur dans le fichier JSON."""
    try:
        with lock:
            data = load_game_data(file_path)
            players = data.setdefault("players", {})
            player = players.setdefault(player_id, {"total_score": 0, "puzzles": {}})

            player["hardcore_resolved"] = resolved
            save_game_data(file_path, data)
            return data
    except Timeout:
        raise RuntimeError("Impossible de mettre à jour le statut hardcore : ressource occupée.")