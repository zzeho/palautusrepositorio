import unittest

from player import Player
from query_builder import QueryBuilder


class QueryBuilderTests(unittest.TestCase):
    def test_empty_query_matches_every_player(self):
        matcher = QueryBuilder().build()

        self.assertTrue(matcher.test(Player("Alex", "PHI", 5, 12)))
        self.assertTrue(matcher.test(Player("Sam", "EDM", 20, 40)))

    def test_fluent_matchers_are_combined(self):
        matcher = (
            QueryBuilder()
            .plays_in("PHI")
            .has_at_least(10, "assists")
            .has_fewer_than(10, "goals")
            .build()
        )

        self.assertTrue(matcher.test(Player("Alex", "PHI", 5, 12)))
        self.assertFalse(matcher.test(Player("Alex", "EDM", 5, 12)))
        self.assertFalse(matcher.test(Player("Alex", "PHI", 10, 12)))

    def test_one_of_combines_independent_queries_without_mutating_base(self):
        query = QueryBuilder()
        matcher = query.one_of(
            query.plays_in("PHI").has_at_least(10, "assists"),
            query.plays_in("EDM").has_at_least(50, "points"),
        ).build()

        self.assertTrue(matcher.test(Player("Alex", "PHI", 5, 12)))
        self.assertTrue(matcher.test(Player("Sam", "EDM", 20, 40)))
        self.assertFalse(matcher.test(Player("Sam", "EDM", 20, 20)))
        self.assertTrue(query.build().test(Player("Sam", "EDM", 20, 20)))

    def test_not_negates_a_built_query_without_mutating_base(self):
        query = QueryBuilder()
        matcher = query.not_(query.plays_in("PHI")).build()

        self.assertFalse(matcher.test(Player("Alex", "PHI", 5, 12)))
        self.assertTrue(matcher.test(Player("Sam", "EDM", 20, 40)))
        self.assertTrue(query.build().test(Player("Alex", "PHI", 5, 12)))


if __name__ == "__main__":
    unittest.main()
