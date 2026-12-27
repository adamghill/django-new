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

## Split settings by environment

New projects have one `settings.py`, because environment variables cover what usually differs between local development and production. If some settings only belong in one environment, you can replace the file with a folder:

```text
config
└── settings
    ├── __init__.py
    ├── base.py
    └── production.py
```

1. Move `config/settings.py` to `config/settings/base.py`.
2. Add another `.parent` to `BASE_DIR` in `base.py`, because the file is now one folder deeper:

   ```python
   BASE_DIR = Path(__file__).resolve().parent.parent.parent
   ```

3. Import the base settings in `config/settings/__init__.py`, so that `config.settings` still works for local development and tests:

   ```python
   from .base import *
   ```

4. Put the settings for production in `config/settings/production.py`:

   ```python
   from .base import *

   SECURE_SSL_REDIRECT = True
   ```

5. Set `DJANGO_SETTINGS_MODULE=config.settings.production` in production. Without it, Django uses the local settings.

```{note}
`django-new` only updates `settings.py`. After you split it, add new apps to `INSTALLED_APPS` in `base.py` yourself. `django-new` shows what to add.
```

## Tests

New projects include `pytest` and `pytest-django` as development dependencies. New `--api` and `--web` projects also have a test to start from in `tests/`.

```bash
uv run pytest
```
