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
        self._matchers.append(Or(*matchers))
        return self

    def _with_matcher(self, matcher):
        new_query = QueryBuilder()
        new_query._matchers = self._matchers + [matcher]
        return new_query