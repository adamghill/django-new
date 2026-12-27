# AGENTS.md

`django-new` is a command that creates Django projects and apps. It calls Django's `startproject` and `startapp`, and then changes the result.

## Conventions

Follows [django-lib-conventions](https://github.com/adamghill/django-lib-conventions) (`../django-lib-conventions/docs/conventions.md`), and not dj-bebop's layer for drop-in libraries.

```bash
just sync        # .venv and the git hooks
just check       # lint, type-check and test: run before you commit
just matrix      # every supported Python and Django; -s tests-3.11 for one Python
just docs-build  # the documentation site; a warning is an error
```

What's different here:

- Tests are in `tests/` by feature instead of in `tests/unit/`.
- There are no benchmarks.

## Tests

- After changing how projects are created, also create one with a clean install, which doesn't have the dev dependencies. `uvx --from .` can run an old cached build instead of your change.

```bash
uv run --isolated --no-dev --python 3.11 django-new mysite {empty folder} --web
```

- Add a test to `tests/cli/test_generated_project.py` when a generated project should behave differently. It runs the project instead of only checking its files.

## Decisions

Read the titles in `docs/adr/` before adding a feature, a flag, or a dependency, and read the records that apply. They include ideas that were already rejected. `0007` has the test for what belongs in generated projects.

## Changes

- Put each concern in its own branch and pull request, always based on `main`.
- For changes that users notice, update `docs/source/` too, not only `CHANGELOG.md`.
- `just release X.Y.Z` commits and tags a release. Pushing the tag publishes it to PyPI, so that step is a person's.
