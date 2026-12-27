# Minimal

Create a Django project with the project and the application in one folder, based on [DEP-15](https://github.com/django/deps/blob/main/accepted/0015-extended-startproject.rst).

```bash
uvx django-new --minimal [name] [folder]
```

## Application Structure

```text
.
├── {name}
│   ├── migrations
│   │   └── __init__.py
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── asgi.py
│   ├── models.py
│   ├── settings.py
│   ├── urls.py
│   ├── views.py
│   └── wsgi.py
├── tests
│   ├── {name}
│   │   └── __init__.py
│   └── __init__.py
├── .env
├── .gitignore
├── manage.py
├── pyproject.toml
└── README.md
```

## With Other Types

`--minimal` can be used with another type to include its files:

```bash
uvx django-new --minimal --api [name] [folder]
uvx django-new --minimal --data [name] [folder]
uvx django-new --minimal --web [name] [folder]
uvx django-new --minimal --worker [name] [folder]
```

With `--api` and `--web`, the example view is at `/`.

It can't be used with `--project`, `--app`, or `--starter`.
