# Outage availability reconstruction

A small library that rebuilds the availability time series of a power unit from the outage messages (UMM) known at a
given time.

```python
from availability import evaluate

evaluate("""
cap: prod_a               | 9-
umm t0: edf, foo#1+prod_a | 11
ava t0: edf, prod_a       | 8-
""")  # []
```

`evaluate` returns one readable failure for each `ava` line that does not match, for example
`line 3: ava t0: edf, prod_a: expected 9-, computed 8-`. A malformed or incoherent scenario raises an exception instead.

## Run a scenario

```bash
uv run python -m availability "
cap: prod_a               | 9-
umm t0: edf, foo#1+prod_a | 11
ava t0: edf, prod_a       | 8-
"
```

It prints `OK`, or one line for each `ava` line that does not match. The exit code is 0 when every `ava` line matches and 1
otherwise. An invalid scenario stops with the exception.

## Run the tests

Requires [uv](https://docs.astral.sh/uv/) and Python 3.12 or later.

```bash
uv run pytest
```

- `tests/unit_tests/`: the use case and the DSL functions alone, with every reconstruction rule in the use case
  tests.
- `tests/functional_tests/`: the `evaluate` contract, with the five public cases.
- `tests/end_to_end_tests/`: `python -m availability` run for real, with its output and exit codes.

Inside each folder, a test sits at the same path as the code it covers: `src/availability/jobs/evaluate.py` is tested in
`tests/functional_tests/jobs/test_evaluate.py`.

Other checks:

```bash
uv run ruff check && uv run ruff format --check && uv run mypy && uv run lint-imports
```

## Design

```
src/availability/
├── domain/availability/use_cases/reconstruct_availability/
│   ├── reconstruct_availability_use_case.py   runs the steps, one private method per rule
│   ├── reconstruct_availability_request.py    the as-of query
│   ├── reconstruct_availability_response.py   the availability by slot
│   ├── model/                                 unit capacity, outage message, slot values
│   ├── filters/                               what the use case asks the message repository for
│   ├── exceptions.py
│   └── services/                              ports: the use case, the repositories
├── infrastructure/
│   ├── dsl/                                   parser, codec, failure formatter
│   └── persistence/in_memory/                 repositories
└── jobs/
    └── evaluate.py                            public entry point, builds the objects and compares each `ava` line
```

The domain is split into business modules, here only `availability`, and each module into use cases. A use case folder
holds everything it needs: model, filter, exceptions and ports. There are no entities or aggregates, because nothing here
has a lifecycle to protect: the input is immutable and the output is computed. There is no application layer either,
because it would only forward calls.

The use case and the repositories sit behind ports, because that is where the outside world plugs in. The use case
receives nothing but those ports. Its rules are private methods, because they are the use case itself, and tests cover
them through `execute`. The parser, the slot codec and the failure formatter are functions, because they hold no state.
`evaluate` builds the objects by hand, in one place: with a single entry point, a dependency injection framework would
add more than it removes. It is a function because the exercise asks for that contract, and the script calls it too.
`import-linter` checks that the domain and the infrastructure never import `jobs/`.

| To add… | Change… |
| --- | --- |
| A real source (EDF, a database) | a new adapter of the repository ports, passed in `evaluate` |
| Another overlap or version rule | the private method that holds it in the use case |
| A new kind of DSL line | a pattern and a branch in `parse_scenario` |
| A new message filter | a field in the filter and a condition in the repository (see below) |
| MW values instead of digits | the codec and the slot pattern of the parser, nothing in the domain |
| A new business question | a new folder in `domain/<module>/use_cases/`, with its own model |

### Filters in a larger project

The in-memory repository applies the filter with one plain condition, which is enough for three fixed fields. In a larger
project, I normally use criteria and specifications, so that filters can grow. A new filter is then:

1. a field in the filter (domain);
2. a field in the criteria (infrastructure);
3. a new specification, which applies that field.

Apart from declaring the new specification where the objects are built, nothing else changes: not the use case, not the
port, not the existing specifications.

## Algorithm

For one query:

1. Load the messages of the provider and unit published up to the query time.
2. For each message ID, keep only the latest version.
3. For each slot, among the messages with a value, keep those with the latest publication time, then take the highest
   unavailability.
4. Return `max(capacity - unavailable, 0)`, or unknown when the capacity is unknown.

## Complexity

With `S` slots, `M` messages in the scenario, `m` messages for the queried provider and unit, and `Q` queries:

- parsing: `O(M × S)` time and memory;
- one query: `O(M + m × S)` time, `O(m + S)` additional memory;
- all queries: `O(Q × (M + m × S))`.

The `M` term comes from the in-memory repository, which checks every message against the filter. A database
adapter would turn the same filter into an indexed query.

Each query is computed from scratch. This keeps the code stateless and independent of input order. With many queries on
the same unit, sorting them by time and applying messages incrementally would avoid the repeated work, at the cost of
handling the slots that a new version uncovers.

## Assumptions

- **Version order**: the version number decides, not the publication time. An older version that arrives late is ignored.
- **Publication time after an update**: an updated message competes with other messages using the publication time of its
  latest version.
- **`-` and `0` differ**: `-` says nothing about the slot, so another message can apply. `0` states that nothing is
  unavailable, and wins over an earlier outage.
- **Cleared slots**: a new version replaces the whole previous one. Slots it leaves empty go back to other active
  messages, or to full capacity.
- **Same version published twice**: both stay active, so on each slot the later publication wins, and at the same time the
  highest unavailability wins.
- **Scope of a version**: versions are tracked per provider and unit. `foo#2+prod_a` does not replace `foo#1+prod_b`.
- **Outage above capacity**: availability stops at 0 (public case 2).
- **As-of**: `ava t2` includes messages published at `t2`. The order of the lines in the scenario has no effect.
- **Invalid input**: an unparseable line or a duplicate capacity raises an exception. So does an `ava` query on a unit without
  capacity, or one that uses a message whose slot count differs from the capacity. Guessing would hide a data problem.
  A message that no query uses (other unit, later publication, replaced version) is parsed, but its unit and slot count
  are not checked.
- **Spaces**: spaces around `:`, `,`, `#`, `+` and `|` are optional. Names cannot contain spaces.
