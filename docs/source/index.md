# Introduction

> Create new Django applications with pizazz. 🚀

## Features ⭐️

- Interactive mode for creating new Django applications.
- Predefined structure for typical use cases:
  - [API](types/api.md)
  - [data-only](types/data.md)
  - [website](types/web.md)
  - [worker](types/worker.md)
- Create new Django applications based on a [`starter` template](starters/index.md).
- Create [minimal](types/minimal.md) projects (aka [DEP-15](https://github.com/django/deps/blob/main/accepted/0015-extended-startproject.rst)) for a streamlined codebase.
- Create files that are typically used in a Django project with sensible defaults:
  - `.env` - Environment variables
  - `.gitignore` - `git` ignore patterns
  - `pyproject.toml` - Python project configuration (PEP 621 compliant)
  - `README.md` - Project documentation
- Create `tests/` in the application directory.
- Add Django apps to `INSTALLED_APPS` automatically when they are created.
- Generate a `summary.html` file with a user-friendly guide to your new Django application.

```bash
uvx django-new [--api | --data | --web | --worker] [name] [folder]
```

ADD MOVIE HERE!

## Goals 🎯

- Strike a balance between `django-admin startproject` and more full-fledged starter projects.
- Have some opinions about the structure for different use cases, but try to avoid prescribing specific libraries.
- Reduce the confusion between a Django's "project" and "app" terminology.
- Be backwards-compatible with existing Django projects.
- Create folders and files automatically with sensible defaults that the majority of developers will need.

> NOTE: this is a work in progress and is not yet ready for production use. If you are an expert Django developer, you might disagree with at least some of the opinions here. That's ok. I am open to different opinions and feedback, but I am focused on handling the 80/20 for new Django projects -- not trying to solve every possible use case.

## Guiding principles 🕯️

- There are a few main use cases for Django; they each serve different use cases, and each has a unique and defined folder structure.
- The distinction between ["project" and "app"](https://docs.djangoproject.com/en/stable/ref/applications/) can be confusing for new developers, and creating a "project" without an "app" is not the norm.
- "Project templates" are under-utilized in the Django community.
- Having a slightly non-ideal standard that mostly works for a majority of developers is better than no standard at all.

### Hot takes 🔥

- Project-specific files, e.g. `settings.py`, should always be in the same folder across different applications, i.e. not named the same as the application.
- Tests should be written with `pytest` and should be located in `tests/` in the application directory, not per Django app.
- Settings should be split into multiple files per environment (e.g. `config/settings/base.py`, `config/settings/production.py`, etc.)
- Knowing when to use either `django-admin` or `manage.py` is confusing.
- The `DJANGO_SETTINGS_MODULE` environment variable is annoying to deal with; there should be simpler patterns for managing different environments.

```{toctree}
:maxdepth: 2
:caption: Basics
:hidden:

self
usage
```

```{toctree}
:caption: Application Types
:maxdepth: 3
:hidden:

types/index
types/api
types/web
types/worker
types/data
types/minimal
```

```{toctree}
:caption: Starters
:maxdepth: 3
:hidden:

starters/index
starters/creating
```

```{toctree}
:caption: Installs
:maxdepth: 3
:hidden:

installs/index
installs/creating
```

```{toctree}
:caption: Advanced
:maxdepth: 3
:hidden:

project
app
```

```{toctree}
:caption: Info
:maxdepth: 3
:hidden:

changelog
code-of-conduct
Code repo <https://github.com/adamghill/django-new>
Sponsor <https://github.com/sponsors/adamghill>
```

```{toctree}
:caption: API
:maxdepth: 3
:hidden:

api/django_new/index
```