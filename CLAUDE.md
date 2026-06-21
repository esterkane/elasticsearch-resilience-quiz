# CLAUDE.md — Elasticsearch Resilience Quiz

## What this is
A single-file, interactive multiple-choice quiz for practising Elasticsearch
relevance, Kafka-to-Elasticsearch ingestion, data modelling, performance tuning,
observability, and resilience patterns (retries, timeouts, circuit breakers,
backoff, bulkheads, probes, caching). It is a learning/study tool, not a service
or library. Everything lives in `elasticsearch_resilience_quiz_colab.py`.

## Run / test commands
There is **no build, no dependency install, no test suite, no linter, and no CI**
in this repo. It uses only the Python standard library (`dataclasses`, `typing`,
`random`, `textwrap`), so nothing needs to be installed.

Run it interactively (locally or in Google Colab):

```bash
python elasticsearch_resilience_quiz_colab.py   # loads the quiz and prints usage
```

Then call the module-level functions:

```python
list_sections()                                   # show the 7 section names
run_quiz(count=10)                                # random 10-question quiz
run_quiz(section="Resilience patterns", count=8)  # one section
run_quiz(seed=42)                                 # repeatable order
review()                                          # show answers + explanations
export_markdown()                                 # write quiz to a local .md file
```

In Google Colab: paste the file into a cell (or `%run elasticsearch_resilience_quiz_colab.py`)
and call the same functions.

- Tests: **none** (N/A).
- Lint / type-check: **none configured** (N/A). The code is plain stdlib Python; it
  is type-annotated but there is no `mypy`/`ruff` config to enforce.
- CI / quality gate: **none** (no `.github/workflows`, no Makefile, no `pyproject.toml`).

## Architecture in 5 lines
1. Two `@dataclass` types: `Choice` (key, text, explanation, `is_correct`) and
   `Question` (id, section, prompt, choices, validation_links).
2. A single module-level list `QUIZ: List[Question]` holds all 31 questions across
   7 sections — this is the entire "data layer".
3. Each question has exactly one choice with `is_correct=True`; explanations cover
   every choice and `validation_links` point to official Elastic/Kafka/Datadog docs.
4. Helper/runner functions (`list_sections`, `show_question`, `review`, `run_quiz`,
   `export_markdown`) read from `QUIZ`; `run_quiz` uses `input()` for interactive answers.
5. No classes beyond the dataclasses, no I/O except `input()`/`print()` and the
   optional Markdown file written by `export_markdown`.

## Invariants I must never break
- **Answer-key correctness (the real invariant):** every `Question` must have
  **exactly one** choice with `is_correct=True`. `run_quiz`/`review` call
  `next(c for c in q.choices if c.is_correct)` — zero correct choices raises
  `StopIteration`; multiple correct choices silently makes the quiz wrong. Keep
  explanations accurate and consistent with which choice is marked correct.
- **Question integrity:** keep `id` values unique, keep each question's `section`
  string spelled identically to its siblings (sections are matched by exact string;
  a typo silently splits a section), and keep `validation_links` pointing to real,
  authoritative docs.
- **Zero-dependency / stdlib-only:** do not add third-party imports or network calls.
  Part of the value is that it runs in a blank Colab cell with no `pip install`.
- **No secrets in git:** the repo currently contains no keys/tokens/credentials and
  needs none — keep it that way. (Provenance-on-every-chunk and planner/pipeline
  determinism invariants from larger RAG projects are **N/A** here.)

## Definition of done
- The file still imports/runs with stdlib only (`python elasticsearch_resilience_quiz_colab.py`
  prints the load banner without error).
- Every question still has exactly one correct choice and a full set of explanations.
- A quick smoke test passes, e.g. `run_quiz(count=3, seed=1)` and `review()` run
  without exceptions; `export_markdown()` writes a valid file.
- README updated if behaviour, functions, or usage changed.
- No secrets committed.
- Tests / type-checks / CI: **N/A** (none exist in this repo — do not claim they passed).

## External services & config
**None.** No backend, no live Elasticsearch/Kafka/Datadog connection, no API keys,
no environment variables, no config files. The quiz only references external systems
as *subject matter*; the `validation_links` are documentation URLs printed as text,
not called at runtime.
