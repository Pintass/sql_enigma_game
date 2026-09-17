import json
import os
from pathlib import Path

from score_enigma import ScoreResult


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
    data = load_game_data(file_path)
    players = data.setdefault("players", {})
    player = players.setdefault(player_id, {"total_score": 0, "puzzles": {}})

    player["puzzles"][puzzle_id] = {
        "difficulty": difficulty,
        "solved": is_solved,
        "errors_count": score_result.errors_count,
        "points_awarded": score_result.points_awarded,
    }

    # Recalcul du total pour le joueur concerné
    player["total_score"] = calculate_player_total(player["puzzles"])

    save_game_data(file_path, data)
    return data