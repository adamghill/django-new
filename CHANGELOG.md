# Changelog

## Unreleased

## 0.10.0

- Add an example task to new `--worker` projects that use Django 6.0 or newer.
- Show what to add to `INSTALLED_APPS` and `urlpatterns` when the project's `settings.py` or `urls.py` can't be found, e.g. when settings are split into multiple files.

## 0.9.0

- **Breaking:** Remove support for Python 3.10 and for Django 4.2, 5.0 and 5.1.
- **Breaking:** Change the defaults of `--python` to `>=3.11` and `--django` to `>=5.2`.
- Support Django 6.0 and 6.1. New projects have the settings of the latest Django that supports your version of Python.
- Show an error when `--minimal` is used with `--project`, `--app`, or `--starter`. Before, it crashed, created nothing, or ignored the starter.

## 0.8.1

- Show which files in a starter have invalid template syntax, instead of a traceback.
- Show hidden files, e.g. `.env`, in the project structure.

## 0.8.0

- Replace variables, e.g. `{{ project_name }}`, in a starter's `pyproject.toml` and `README.md`.
- Show a warning when a starter uses an unknown variable, or when `--python` or `--django` is ignored because the starter has its own `pyproject.toml`.
- Use a starter from GitHub with `--starter=owner/repo`, `owner/repo/folder`, or `owner/repo/folder@version`.

## 0.7.0

- Remove the beta `--install` flag. `django-new` is now focused on creating projects and apps.
- Format `settings.py` with `ruff` or `black`, if available, after adding an app to `INSTALLED_APPS`.
- Keep multi-line lists tidy when neither `ruff` nor `black` is available.
- Read `DEBUG`, `SECRET_KEY`, and `ALLOWED_HOSTS` from environment variables in new projects.
- Add default patterns to the generated `.gitignore`, including `.env`.
- Include the URLs of new `--api` and `--web` apps in the project's `urls.py`.
- Add an index view to `--web` and `--api` apps.
- Redirect `/` to `/api/` in new `--api` projects.
- Add the `static` folder created by `--web` to `STATICFILES_DIRS`.
- Show what to change by hand, instead of crashing, when `INSTALLED_APPS` can't be updated.
- Support `--api`, `--data`, `--web`, and `--worker` with `--minimal`.
- Add `pytest` and `pytest-django` to the dev dependencies of new projects, and a test to new `--api` and `--web` projects.

## 0.6.1

- Fix fallback to `app_name` in summarizer.

## 0.6.0

- Lots of UI tweaks to the CLI.
- Add `--data` application type.
- Generate markdown files for each action that `django-new` performs.
- Generate `summary.html` for a user-friendly summary of all actions.
- BETA: Added `--install` flag to install packages (only `whitenoise` is supported currently).

## 0.5.0

- Fix checking for running under `uvx`.
- Add `--verbose` flag to show more output.
- Add `--python` flag to specify Python version.
- Add `--django` flag to specify Django version.
- Create folder under `tests` when adding a new app.

## 0.4.0

- Interactive mode for name and folder.
- Show tree structure after application creation.
- Cleaned up prompts and output formatting.

## 0.3.0

- Add `--starter` flag to use custom project templates.
- Improved handling of existing folders by prompting the user.
- Add `--version`.

## 0.2.0

- Initial release with basic project and app generation capabilities.
- Support for creating APIs, websites, and workers.
- Support creating minimal applications similar to DEP-15.

## 0.1.0

- Initial release to start a discussion around figuring out the goals and requirements.
