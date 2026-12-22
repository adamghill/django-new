---
decided: 2026-12-21
recorded: 2026-12-22
---

# Only create projects and apps, don't install packages

Version 0.6.0 included a beta `--install` flag that added a package to a project and updated its settings, starting with `whitenoise`. We removed it because it is a different and larger problem. Every package needs a recipe that is kept up to date, and existing projects have settings files that we didn't generate and can't predict.

A separate library, with the working name `django-install`, might solve this in the future. The code is on the `django-install` branch.

## Consequences

- `django-new` only keeps the operations that it needs to create projects and apps.
- If `django-install` becomes a library, it should start with a copy of the operations. Extract shared code only when it is clear what both need.
