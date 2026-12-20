import re

from matchers import And, HasAtLeast, PlaysIn, All, Not, HasFewerThan, Or


class QueryBuilder:
    def __init__(self):
        self._matchers = []

    def plays_in(self, team):
        return self._with_matcher(PlaysIn(team))

    def has_at_least(self, value, attr):
        return self._with_matcher(HasAtLeast(value, attr))

    def has_fewer_than(self, value, attr):
        return self._with_matcher(HasFewerThan(value, attr))

    def build(self):
        if not self._matchers:
            return All()

        return And(*self._matchers)

    def one_of(self, *queries):
        matchers = [query.build() for query in queries]
        return self._with_matcher(Or(*matchers))

    def not_(self, query):
        return self._with_matcher(Not(query.build()))

    def _with_matcher(self, matcher):
        new_query = QueryBuilder()
        new_query._matchers = self._matchers + [matcher]
        return new_query


def parse(query):
    if not isinstance(query, str) or not query.strip():
        raise ValueError("Query must be a non-empty string")

    alternatives = []
    for and_group in re.split(r"\s+or\s+", query.strip()):
        builder = QueryBuilder()
        predicates = re.split(r"\s+and\s+", and_group.strip())

        for predicate in predicates:
            predicate = predicate.strip()
            team_match = re.fullmatch(r"team\s*=\s*([A-Za-z0-9_-]+)", predicate)
            if team_match:
                builder = builder.plays_in(team_match.group(1))
                continue

            attribute_match = re.fullmatch(
                r"([A-Za-z_]\w*)\s*(>=|<)\s*(-?\d+)",
                predicate,
            )
            if not attribute_match:
                raise ValueError(f"Invalid query predicate: {predicate!r}")

            attribute, operator, value = attribute_match.groups()
            value = int(value)
            if operator == ">=":
                builder = builder.has_at_least(value, attribute)
            else:
                builder = builder.has_fewer_than(value, attribute)

        alternatives.append(builder)

    if len(alternatives) == 1:
        return alternatives[0].build()

    return QueryBuilder().one_of(*alternatives).build()