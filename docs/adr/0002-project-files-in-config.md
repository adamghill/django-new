---
decided: 2025-11-26
recorded: 2026-12-22, from the commit history and README
---

# Put project-level files in `config`

`startproject` puts `settings.py`, the root `urls.py`, and the `asgi.py`/`wsgi.py` files in a folder with the same name as the project. `django-new` always calls that folder `config`, so it is in the same place in every project and can't be mistaken for an app.

The exception is `--minimal`, which follows [DEP-15](https://github.com/django/deps/blob/main/accepted/0015-extended-startproject.rst) and puts the project-level files and the app in one folder with the name of the application.

## Consequences

- The name of the application is not in the folder structure of a new `--web`, `--api`, `--data`, or `--worker` project. It is only in files like `pyproject.toml` and `README.md`.
- Code that needs a project-level file has to handle both layouts.
