# Outage availability reconstruction

A small library that rebuilds the availability of a power unit from the outage messages (UMM) known at a given time.

```python
from availability import evaluate

evaluate("""
cap: prod_a               | 9-
umm t0: edf, foo#1+prod_a | 11
ava t0: edf, prod_a       | 8-
""")  # []
```

`evaluate` returns one line for each `ava` line that does not match, for example
`line 3: ava t0: edf, prod_a: expected 9-, computed 8-`. An invalid scenario raises an exception.

The same from a terminal, with exit code 0 when everything matches and 1 otherwise:

```bash
uv run python -m availability "
cap: prod_a               | 9-
umm t0: edf, foo#1+prod_a | 11
ava t0: edf, prod_a       | 8-
"
```

## Run the tests

Requires [uv](https://docs.astral.sh/uv/) and Python 3.12 or later.

```bash
uv run pytest
```

- `tests/unit_tests/`: each reconstruction rule, and the DSL functions.
- `tests/functional_tests/`: the `evaluate` contract, with the five public cases.
- `tests/end_to_end_tests/`: the command above, with its output and exit codes.

Other checks: `uv run ruff check && uv run ruff format --check && uv run mypy && uv run lint-imports`

## Design

```
src/availability/
├── domain/availability/use_cases/reconstruct_availability/   the use case, its model, filter and ports
├── infrastructure/
│   ├── dsl/                                                  parser, slot codec, failure formatter
│   └── persistence/in_memory/                                repositories
└── jobs/evaluate.py                                          entry point, builds the objects
```

The code is organised by use case: its folder holds everything it needs, and its rules are private methods. There are no
entities or aggregates, because the input is immutable and the output is computed. The domain never imports the
infrastructure, and `import-linter` checks it.

| To add… | Change… |
| --- | --- |
| A real source (EDF, a database) | a new adapter of the repository ports, passed in `evaluate` |
| Another overlap or version rule | the private method that holds it in the use case |
| A new kind of DSL line | a pattern and a branch in `parse_scenario` |
| A new message filter | a field in the filter and a condition in the repository |

In a larger project, I normally use criteria and specifications for filters. A new filter is then a field in the filter
(domain), a field in the criteria (infrastructure) and a new specification, without touching the existing ones.

## Algorithm and complexity

For each `ava` line:

1. Take the messages of the provider and unit published up to the query time.
2. Keep the latest version of each message ID.
3. For each slot, keep the latest publication, then the highest unavailability.
4. Return `max(capacity - unavailable, 0)`, or `-` when the capacity is unknown.

With `S` slots, `M` messages, `m` messages for the queried provider and unit, and `Q` queries:

- parsing: `O(M × S)` time and memory;
- all queries: `O(Q × (M + m × S))` time.

Each query is computed from scratch, which is simple and independent of line order. With many queries, applying the
messages incrementally in time order would avoid repeated work, but a new version can clear slots, which is harder to
handle.

## Assumptions

- **Versions**: the highest number wins, even if an older version arrives later. It replaces the whole previous version:
  slots it leaves empty go back to other messages, or to full capacity.
- **Scope of a version**: versions are tracked per provider and unit.
- **Publication time**: an updated message competes with the others using the time of its latest version.
- **Same version published twice**: both stay active, and the overlap rules apply between them.
- **`-` and `0` differ**: `-` says nothing about the slot. `0` means nothing is unavailable, and replaces an earlier outage.
- **Outage above capacity**: availability stops at 0 (public case 2).
- **As-of**: `ava t2` includes messages published at `t2`.
- **Invalid input**: an unreadable line, a duplicate capacity, a missing capacity, or a message whose slot count differs from the
  capacity raises an exception. The last two are only checked for the units and messages that a query uses.
