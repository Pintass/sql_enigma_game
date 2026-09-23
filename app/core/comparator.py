"""Module de comparaison et validation de la réponse finale saisie par le joueur."""

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class ComparisonResult:
    is_correct: bool
    message: str


def normalize_value(value):
    """Nettoie et normalise une entrée utilisateur ou attendue."""
    if value is None:
        return ""
    text = str(value).strip().lower()
    return re.sub(r"\s+", " ", text) # Permet d'eviter les double espaces et/ou les tabulations accidentels


def compare_answer(user_input, expected_answer):
    """Compare la réponse saisie par le joueur avec la solution attendue.

    Gère l'équivalence numérique (ex : 1984 == 1984.0 ou formats avec virgule)
    et la tolérance sur la casse et les espaces superflus.
    """
    user_str = normalize_value(user_input)
    expected_str = normalize_value(expected_answer)

    if not user_str:
        return ComparisonResult(
            is_correct=False,
            message="La réponse saisie est vide.",
        )

    # Comparaison numérique
    try:
        num_user = float(user_str.replace(",", "."))
        num_exp = float(expected_str.replace(",", "."))
        if abs(num_user - num_exp) < 1e-6: # 1e-6 et pas 0 pour eviter le cas 0.1 + 0.2 != 0.3 
            return ComparisonResult(is_correct=True, message="Bonne réponse.")
    except ValueError:
        pass

    # Comparaison textuelle
    if user_str == expected_str:
        return ComparisonResult(is_correct=True, message="Bonne réponse.")

    return ComparisonResult(is_correct=False, message="Mauvaise réponse.")