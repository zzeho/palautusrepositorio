import unittest

from player import Player
from query_builder import parse


class QueryParserTests(unittest.TestCase):
    def test_parses_team_equality(self):
        matcher = parse("team = PHI")

        self.assertTrue(matcher.test(Player("Alex", "PHI", 5, 12)))
        self.assertFalse(matcher.test(Player("Sam", "EDM", 20, 40)))

    def test_parses_numeric_comparisons(self):
        at_least = parse("goals >= 10")
        fewer_than = parse("goals < 10")

        self.assertTrue(at_least.test(Player("Alex", "PHI", 10, 12)))
        self.assertFalse(at_least.test(Player("Sam", "EDM", 9, 12)))
        self.assertTrue(fewer_than.test(Player("Sam", "EDM", 9, 12)))
        self.assertFalse(fewer_than.test(Player("Alex", "PHI", 10, 12)))

    def test_and_precedes_or(self):
        matcher = parse("team = PHI or team = EDM and goals >= 20")

        self.assertTrue(matcher.test(Player("Alex", "PHI", 1, 0)))
        self.assertTrue(matcher.test(Player("Sam", "EDM", 20, 0)))
        self.assertFalse(matcher.test(Player("Sam", "EDM", 19, 0)))
        self.assertFalse(matcher.test(Player("Pat", "NYR", 30, 0)))

    def test_parses_example_query_with_and_and_or(self):
        matcher = parse(
            "team = PHI and assists >= 10 and goals < 10 "
            "or team = EDM and points >= 50"
        )

        self.assertTrue(matcher.test(Player("Alex", "PHI", 5, 10)))
        self.assertTrue(matcher.test(Player("Sam", "EDM", 20, 30)))
        self.assertFalse(matcher.test(Player("Alex", "PHI", 10, 10)))
        self.assertFalse(matcher.test(Player("Sam", "EDM", 20, 29)))

    def test_malformed_queries_raise_value_error(self):
        invalid_queries = (
            "",
            "team = PHI and",
            "goals == 10",
            "goals >= many",
        )

        for query in invalid_queries:
            with self.subTest(query=query):
                with self.assertRaises(ValueError):
                    parse(query)


if __name__ == "__main__":
    unittest.main()
