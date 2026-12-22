---
decided: 2025-11-26, and extended with operations on 2025-12-03
recorded: 2026-12-22, from the commit history; the reasons are inferred
---

# Edit Python files with `libcst`

Adding an app changes files that belong to the user, like `settings.py` and `urls.py`. We parse them with `libcst` because it keeps comments and formatting, which the standard library's `ast` does not, and because searching and replacing text would break on code that is formatted differently than expected. Each kind of edit is an `Operation`, and a `Transformation` applies operations to files inside the project.

## Consequences

- If a file doesn't have the expected structure, e.g. `urlpatterns` is not a list, the operation fails instead of guessing. The caller should tell the user what to change by hand.
- `ruff` or `black` formats the result if one is available, but neither is a dependency. An operation has to produce well-formatted code on its own.
