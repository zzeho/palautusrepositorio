# Query language

`parse()` converts a query string into a matcher. The returned matcher can be
used to test a player directly or passed to `Statistics.matches()`.

## Syntax

| Expression | Meaning | Example |
| --- | --- | --- |
| `team = TEAM` | Match players whose team equals the supplied team code. | `team = PHI` |
| `attribute >= integer` | Match players whose numeric attribute is greater than or equal to an integer. | `assists >= 10` |
| `attribute < integer` | Match players whose numeric attribute is less than an integer. | `goals < 10` |
| `and` | Require both adjoining conditions to match. | `team = PHI and goals >= 10` |
| `or` | Match either adjoining condition or group. | `team = PHI or team = EDM` |

Attribute names must be identifiers, and comparison values must be integers.
Team codes use letters, digits, underscores, or hyphens. The logical operators
are lowercase and must be separated from their conditions by whitespace.
`and` has higher precedence than `or`. Parentheses and other operators are not
supported.

For example:

```text
team = PHI and assists >= 10 and goals < 10 or team = EDM and points >= 50
```

This matches a Philadelphia player who has at least 10 assists and fewer than
10 goals, or an Edmonton player who has at least 50 points.

## Usage

```python
from query_builder import parse

matcher = parse(
    "team = PHI and assists >= 10 and goals < 10 "
    "or team = EDM and points >= 50"
)

matching_players = stats.matches(matcher)
for player in matching_players:
    print(player)
```

`stats` can be a `Statistics` instance, as in `index.py`. The parser returns a
matcher with a `test(player)` method; `Statistics.matches()` uses that method to
filter its players.

## Implementation structure

The parser in `query_builder.py` first separates the query into `or` groups,
then separates each group into `and` predicates. This grouping implements the
operator precedence. Each predicate is added through the existing
`QueryBuilder` methods:

- `team = TEAM` uses `plays_in(TEAM)`.
- `attribute >= integer` uses `has_at_least(integer, attribute)`.
- `attribute < integer` uses `has_fewer_than(integer, attribute)`.

Each `and` group is built as a query. When there is more than one group,
`one_of()` combines them using the existing `Or` matcher. The builder's
`build()` method uses `And` for chained conditions. Predicate evaluation stays
in the existing matcher classes; the parser only translates the string into
builder calls.

An empty query or an invalid predicate raises `ValueError`.

### Parsing flow

```mermaid
flowchart TD
    Q["Query string"] --> O["Split on lowercase 'or'"]
    O --> G["For each OR group"]
    G --> A["Split group on lowercase 'and'"]
    A --> P["Parse each predicate"]
    P --> B["Add predicate through QueryBuilder"]
    B --> C["Build AND group"]
    C --> M{"More than one group?"}
    M -- "No" --> R["Return group matcher"]
    M -- "Yes" --> OR["Combine groups with one_of()"]
    OR --> R
```

### How conditions are combined

Every predicate in an `and` group must match. Across `or` groups, any matching
group is sufficient:

```mermaid
flowchart TD
    ROOT["Query matches"] --> ANY{"Any OR group matches?"}
    ANY --> G1["Group 1: all conditions match"]
    ANY --> G2["Group 2: all conditions match"]
    G1 --> C11["team = PHI"]
    G1 --> C12["assists >= 10"]
    G1 --> C13["goals < 10"]
    G2 --> C21["team = EDM"]
    G2 --> C22["points >= 50"]
```
