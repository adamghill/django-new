---
decided: 2025-11-26, and 2025-11-30 for starters
recorded: 2026-12-22, from the commit history; the reasons are inferred
---

# Build on Django's `startproject` and `startapp`

`django-new` calls Django's own commands and then changes the result, instead of having its own copy of every file. The generated files match the installed version of Django without any work from us, and we only maintain what is different. Starters use `startproject --template` for the same reason: existing Django project templates work without a new format.

## Consequences

- Django is a runtime dependency of `django-new`, and its version decides what the generated files look like.
- We have to modify generated files instead of writing them. See [ADR 0004](0004-edit-python-with-libcst.md).
- Starters have the limits of `startproject --template`. For example, variables are only replaced in `.py` files and the files that `django-new` names (`pyproject.toml` and `README.md`), and an archive can only contain one starter. For `owner/repo/folder`, `django-new` downloads the repository itself and gives `startproject` the local folder.

Using Django's templates directly, without calling the commands, has been considered because the commands might be slow. That would change how the files are created, but not the decision to use Django's versions of them.
