# Usage

```{note}
`django-new` is designed to be used with `uv`.

1. Install [`uv`](https://docs.astral.sh/uv/getting-started/installation/) if you haven't already.
2. `uv self update` to ensure you have the latest version of `uv`.
```

```bash
uvx django-new [--api | --data | --web | --worker] [name] [folder]
```

## Interactive mode

When no arguments are provided, `django-new` will prompt you for the application name and folder location.

```bash
uvx django-new
```

## Use cases

- [API](types/api.md)
- [Data-only](types/data.md)
- [Website](types/web.md)
- [Worker](types/worker.md)
- [Minimal](types/minimal.md)
- [Starters](starters/index.md)
- [Project-only](project.md)
- [App-only](app.md)

## Environment variables

`settings.py` reads `DEBUG`, `SECRET_KEY`, and `ALLOWED_HOSTS` from environment variables, and falls back to defaults for local development. Use `uv` to load them from `.env`:

```bash
uv run --env-file .env python manage.py runserver
```

`.env` is ignored by `git`. Set real values for all three variables in production.

## Tests

New projects include `pytest` and `pytest-django` as development dependencies. New `--api` and `--web` projects also have a test to start from in `tests/`.

```bash
uv run pytest
```
