# Tests

```bash
uv run pytest
```

- CI runs the tests on Python 3.10 to 3.14, and `ruff`. Run `uv run ruff check` and `uv run ruff format` before you commit.
- When an error from `ruff` is intended, add `# noqa: {code} - {reason}`.
- The `fake_fs` fixture reads packages from `.venv` in the root of the repository. To test another version of Python, use a second checkout with its own `.venv`, not `UV_PROJECT_ENVIRONMENT`.
- CI checks the types in `src` with `uv run ty check`. Run it before you commit. When an error is intended, add `# ty: ignore[{rule}] - {reason}`.
- After changing how projects are created, also create one with a clean install, which doesn't have the dev dependencies. `uvx --from .` can run an old cached build instead of your change.

```bash
uv run --isolated --no-dev --python 3.10 django-new mysite {empty folder} --web
```

# Decisions

Read the titles in `docs/adr/` before adding a feature, a flag, or a dependency, and read the records that apply. They include ideas that were already rejected. `0007` has the test for what belongs in generated projects.

# Changes

- Put each concern in its own branch and pull request.
- For changes that users notice, add a line under `## Unreleased` in `CHANGELOG.md` and update `docs/source/`.
- Add a test to `tests/cli/test_generated_project.py` when a generated project should behave differently. It runs the project instead of only checking its files.
