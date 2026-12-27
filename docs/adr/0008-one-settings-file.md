---
decided: 2026-12-27
recorded: 2026-12-27
---

# Create one settings file, don't split it by environment

The README said that settings should be split into files like `config/settings/base.py` and `config/settings/production.py`, but `django-new` never did that. We decided to keep one `settings.py`. Since [ADR 0006](0006-settings-from-environment-without-a-library.md), what differs between environments comes from environment variables, so a split would be a second way to do the same thing.

Splitting is structure, so [ADR 0007](0007-opinionated-structure-neutral-libraries.md) allows it. It was rejected for other reasons:

- A new project has almost nothing to put in `production.py`.
- Django has no standard way to choose between the files. `manage.py`, `asgi.py`, and `wsgi.py` need a default for `DJANGO_SETTINGS_MODULE`. If it is the local settings, it is easy to run production with them by mistake. If it is the production settings, local development needs extra setup.
- Splitting the file later is a small change, and a project that needs it knows which settings to move.

## Consequences

- Projects that grow settings for only one environment have to split the file themselves. The steps are in `docs/source/usage.md`.
- `django-new` only looks for `settings.py`, so in a project with split settings it shows what to add to `INSTALLED_APPS` instead of adding it.
- A starter can still have split settings.
