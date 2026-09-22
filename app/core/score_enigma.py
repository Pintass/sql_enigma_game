from dataclasses import dataclass
from enum import Enum


class Difficulty(str, Enum):
    EASY = "facile"
    MEDIUM = "moyen"
    HARD = "difficile"
    MAX = "hardcore"

POINTS_BASE = {
    Difficulty.EASY: 5,
    Difficulty.MEDIUM: 10,
    Difficulty.HARD: 15,
    Difficulty.MAX: 20
}

PENALTIES = {
    Difficulty.EASY: 1,
    Difficulty.MEDIUM: 3,
    Difficulty.HARD: 4,
    Difficulty.MAX: 5
}

MAX_ERRORS = 3
HINT_PENALTY = 1

class ScoringError(ValueError):
    """Exception levée en cas d'argument ou d'état de score invalide."""

@dataclass(frozen=True)
class ScoreResult:
    points_awarded: int
    potential_points: int
    errors_count: int
    is_locked: bool
    hint_used: bool

def parse_difficulty(level):
    """Normalise et valide le niveau de difficulté."""
    if isinstance(level, Difficulty):
        return level
    try:
        return Difficulty(level.strip().lower())
    except ValueError:
        valid = [d.value for d in Difficulty]
        raise ScoringError(f"Difficulté invalide : '{level}'. Valeurs acceptées : {valid}")

def can_attempt(errors_count):
    """Vérifie si le joueur peut encore soumettre une réponse."""
    return errors_count < MAX_ERRORS

def compute_potential_points(difficulty, errors_count, hint_used: bool = False):
    """
    Calcule les points restants à gagner en fonction des erreurs déjà réalisées.
    (Le score ne peut pas descendre en dessous de 0.)
    """
    diff = parse_difficulty(difficulty)
    if errors_count < 0:
        raise ScoringError("Le nombre d'erreurs ne peut pas être négatif !")

    base = POINTS_BASE[diff]
    penalty = PENALTIES[diff] * errors_count
    hint_deduction = HINT_PENALTY if hint_used else 0
    return max(0, base - penalty - hint_deduction)

def evaluate_answer(
    difficulty,
    errors_count,
    is_correct,
    hint_used: bool = False
):
    """Évalue une tentative et renvoie l'état du score et du verrouillage."""
    if not can_attempt(errors_count):
        return ScoreResult(
            points_awarded=0,
            potential_points=0,
            errors_count=errors_count,
            is_locked=True,
            hint_used=hint_used
        )

    if is_correct:
        points = compute_potential_points(difficulty, errors_count, hint_used=hint_used)
        return ScoreResult(
            points_awarded=points,
            potential_points=points,
            errors_count=errors_count,
            is_locked=True,
            hint_used=hint_used
        )

    new_errors = errors_count + 1
    locked = not can_attempt(new_errors)
    potential = compute_potential_points(difficulty, new_errors, hint_used=hint_used) if not locked else 0

    return ScoreResult(
        points_awarded=0,
        potential_points=potential,
        errors_count=new_errors,
        is_locked=locked,
        hint_used=hint_used
    )
