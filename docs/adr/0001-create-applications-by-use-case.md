---
decided: 2025-11-26
recorded: 2026-12-22, from the commit history and README
---

# Create a project and app together, based on a use case

Django treats "project" and "app" as separate things that are created with separate commands, which confuses new developers. `django-new` has one command that creates both, and the flags describe what is being built (`--web`, `--api`, `--worker`, and later `--data`) instead of Django's terminology. If the folder already contains a project, the same command adds an app to it.

## Consequences

- A project without an app, or an app without a project, is the outlier. Both are possible, but need an explicit flag (`--project` or `--app`).
- Each use case has its own defined file structure, so a new use case is a new flag and a new `AppCreator` subclass.
- `django-new` has to detect whether a project already exists. It does this by looking for `manage.py`.
