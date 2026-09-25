import unittest

from .score_enigma import (
    MAX_ERRORS,
    POINTS_BASE,
    Difficulty,
    ScoringError,
    can_attempt,
    compute_potential_points,
    evaluate_answer,
    parse_difficulty,
)


class TestScoring(unittest.TestCase):

    def test_parse_difficulty_valid(self):
        """Vérifie la normalisation des str valides et des énumérations."""
        self.assertEqual(parse_difficulty("facile"), Difficulty.EASY)
        self.assertEqual(parse_difficulty("MOYEN "), Difficulty.MEDIUM)
        self.assertEqual(parse_difficulty("Difficile"), Difficulty.HARD)
        self.assertEqual(parse_difficulty("HarDCore"), Difficulty.MAX)
        self.assertEqual(parse_difficulty(Difficulty.EASY), Difficulty.EASY)

    def test_parse_difficulty_invalid(self):
        """Vérifie qu'une exception est levée pour un niveau inconnu."""
        with self.assertRaises(ScoringError):
            parse_difficulty("expert")
        with self.assertRaises(ScoringError):
            parse_difficulty("")

    def test_can_attempt(self):
        """Vérifie la possibilité de soumettre une réponse en fonction du nombre d'erreur"""
        self.assertTrue(can_attempt(0))
        self.assertTrue(can_attempt(1))
        self.assertTrue(can_attempt(2))
        self.assertFalse(can_attempt(MAX_ERRORS))
        self.assertFalse(can_attempt(MAX_ERRORS + 1))

    def test_compute_potential_points_without_errors(self):
        """Vérifie le barème de base de chaque niveau (à 0 erreur)."""
        self.assertEqual(compute_potential_points("facile", 0), POINTS_BASE[Difficulty.EASY])
        self.assertEqual(compute_potential_points("moyen", 0), POINTS_BASE[Difficulty.MEDIUM])
        self.assertEqual(compute_potential_points("difficile", 0), POINTS_BASE[Difficulty.HARD])
        self.assertEqual(compute_potential_points("hardcore", 0), POINTS_BASE[Difficulty.MAX])


    def test_compute_potential_points_with_penalties(self):
        """Vérifie la réduction progressive des points après 1 ou 2 erreur(s)."""
        # RAPPEL : Calcul des points en facile : 5 - (1 * nombre d'erreur)
        self.assertEqual(compute_potential_points("facile", 2), 3)
        # RAPPEL : Calcul des points en moyen : 10 - (3 * nombre d'erreur)
        self.assertEqual(compute_potential_points("moyen", 1), 7)
        # RAPPEL : Calcul des points en facile : 15 - (4 * nombre d'erreur)
        self.assertEqual(compute_potential_points("difficile", 2), 7)
        # RAPPEL : Calcul des points en hardcore : 20 - (5 * nombre d'erreur)
        self.assertEqual(compute_potential_points("hardcore", 1), 15)

    def test_compute_potential_points_never_negative(self):
        """Vérifie qu'un nombre de point ne peut pas être négatif."""
        # En difficile, avec 10 erreurs fictives : 15 - (4 * 5) = -5 -> 0
        self.assertEqual(compute_potential_points("difficile", 5), 0)

    def test_compute_potential_points_negative_errors_raises(self):
        """Vérifie qu'un nombre d'erreurs négatif renvoie une erreur."""
        with self.assertRaises(ScoringError):
            compute_potential_points("facile", -1)

    def test_evaluate_answer_correct_first_try(self):
        """Vérifie les variables en cas de validation réussie dès la première tentative."""
        result = evaluate_answer(Difficulty.MEDIUM, errors_count=0, is_correct=True)
        self.assertEqual(result.points_awarded, 10)
        self.assertEqual(result.potential_points, 10)
        self.assertEqual(result.errors_count, 0)
        self.assertTrue(result.is_locked)

    def test_evaluate_answer_correct_after_errors(self):
        """Vérifie les varaible en cas de validation réussie après des erreurs."""
        # Score au niveau Moyen avec 1 erreur : 10 - 2 = 7 pts
        result = evaluate_answer(Difficulty.MEDIUM, errors_count=1, is_correct=True)
        self.assertEqual(result.points_awarded, 7)
        self.assertEqual(result.errors_count, 1)
        self.assertTrue(result.is_locked)

    def test_evaluate_answer_wrong_attempt_not_terminal(self):
        """Vérifie une mauvaise réponse qui ne bloque pas encore l'énigme."""
        # Facile : passe de 0 à 1 erreur, potentiel passe de 5 à 4
        result = evaluate_answer(Difficulty.EASY, errors_count=0, is_correct=False)
        self.assertEqual(result.points_awarded, 0)
        self.assertEqual(result.potential_points, 4)
        self.assertEqual(result.errors_count, 1)
        self.assertFalse(result.is_locked)

    def test_evaluate_answer_reaches_max_errors(self):
        """Vérifie le blocage de l'énigme dès que la 3e erreur est atteinte."""
        # Difficile : 2 erreurs existantes + 1 mauvaise réponse -> 3 erreurs
        result = evaluate_answer(Difficulty.MAX, errors_count=2, is_correct=False)
        self.assertEqual(result.points_awarded, 0)
        self.assertEqual(result.potential_points, 0)
        self.assertEqual(result.errors_count, 3)
        self.assertTrue(result.is_locked)

    def test_evaluate_answer_already_locked(self):
        """Vérifie ce qu'il se passe si on essaie de répondre à une énigme déjà verrouillée."""
        result = evaluate_answer(Difficulty.HARD, errors_count=3, is_correct=True)
        self.assertEqual(result.points_awarded, 0)
        self.assertEqual(result.potential_points, 0)
        self.assertEqual(result.errors_count, 3)
        self.assertTrue(result.is_locked)


if __name__ == "__main__":
    unittest.main()