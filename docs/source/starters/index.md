# Overview

A starter is a Django project template with its own structure, packages, and settings. `django-new` uses Django's [`startproject --template`](https://docs.djangoproject.com/en/stable/ref/django-admin/#cmdoption-startapp-template) to create a project from it.

```bash
uvx django-new --starter={path} [name] [folder]
```

`--starter` can't be used with other types, like `--api` or `--web`.

```{warning}
A starter contains code that will run on your computer. Look through starters from sources that you don't trust before using them.
```

## Where Starters Come From

`{path}` can be:

- A folder, e.g. `--starter=../my-starter`
- An archive, e.g. `--starter=my-starter.zip`
- A public GitHub repository, e.g. `--starter={user}/{repo}`
- A folder in a public GitHub repository, e.g. `--starter={user}/{repo}/{folder}`
- A URL of an archive, e.g. `--starter=https://github.com/{user}/{repo}/archive/main.zip`

Add `@` and a tag, branch, or commit to use a specific version from GitHub, e.g. `--starter={user}/{repo}/{folder}@1.0.0`. If there is a local folder with the same name, it is used instead.

The URL of a `git` repository, e.g. `https://github.com/{user}/{repo}.git`, doesn't work. Use `{user}/{repo}` or the URL of its archive instead.

## Files Added by django-new

These files are created if the starter doesn't include them:

- `.env`
- `.gitignore`
- `pyproject.toml`
- `README.md`

`--python` and `--django` are only used to create `pyproject.toml`, so `django-new` shows a warning when they are ignored because the starter already has one.

See [creating a starter](creating.md) to make your own.
