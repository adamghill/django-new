---
decided: 2026-12-22
recorded: 2026-12-22
---

# Read settings from the environment without a library

New projects have a `.env` file, but nothing read it. Now `settings.py` reads `DEBUG`, `SECRET_KEY`, and `ALLOWED_HOSTS` with `os.environ`, and `uv run --env-file .env` loads the file. The usual approach is a library like `python-dotenv` or `django-environ`, but that would add a dependency to every project for something that `uv` already does.

## Consequences

- `python manage.py runserver` without `uv` ignores `.env`, without a warning. The settings have defaults for local development so that it still works, and a comment in `.env` shows how to load it. A warning in `manage.py` was rejected because it adds custom code to every project, and shows up even when the defaults are all that is needed.
- Those defaults include `DEBUG=True` and an insecure `SECRET_KEY`, like Django's own template. All three variables must be set in production.
- `.env` contains a secret key, so the generated `.gitignore` has to include it.
