import unittest

from .comparator import compare_answer, normalize_value


class TestComparator(unittest.TestCase):

    def test_normalize_value_none(self):
        """Vérifie qu'une valeur None renvoie une chaîne vide."""
        self.assertEqual(normalize_value(None), "")

    def test_normalize_value_spaces_and_casing(self):
        """Vérifie la mise en minuscules et la réduction des espaces internes/externes."""
        self.assertEqual(normalize_value("  GhostBusters   "), "ghostbusters")
        self.assertEqual(
            normalize_value("Ivan \t  Reitman \n"),
            "ivan reitman",
        )

    def test_compare_answer_empty_input(self):
        """Rejette les saisies vides."""
        res_empty = compare_answer("", "1984")
        self.assertFalse(res_empty.is_correct)
        self.assertEqual(res_empty.message, "La réponse saisie est vide.")

        res_none = compare_answer(None, "1984")
        self.assertFalse(res_none.is_correct)

    def test_compare_answer_text_exact_and_fuzzy(self):
        """Valide les textes insensibles à la casse et aux espaces parasites."""
        res1 = compare_answer("Ivan Reitman", "ivan reitman")
        self.assertTrue(res1.is_correct)

        res2 = compare_answer("  ivan    reitman ", "Ivan Reitman")
        self.assertTrue(res2.is_correct)

        res3 = compare_answer("Dan Aykroyd", "Ivan Reitman")
        self.assertFalse(res3.is_correct)
        self.assertEqual(res3.message, "Mauvaise réponse.")

    def test_compare_answer_numeric_integers(self):
        """Valide l'égalité pour des nombres entiers ou des dates."""
        self.assertTrue(compare_answer("1984", 1984).is_correct)
        self.assertTrue(compare_answer(1984, "1984").is_correct)

        self.assertTrue(compare_answer("  1984  ", 1984).is_correct)

        self.assertFalse(compare_answer("1985", 1984).is_correct)

    def test_compare_answer_numeric_floats_and_commas(self):
        """Valide les nombres flottants et le support de la virgule décimale."""
        self.assertTrue(compare_answer("12,5", 12.5).is_correct)
        self.assertTrue(compare_answer("12.5", "12,5").is_correct)

        self.assertTrue(compare_answer("42.0", 42).is_correct)

        self.assertTrue(compare_answer(0.1 + 0.2, 0.3).is_correct)


if __name__ == "__main__":
    unittest.main()