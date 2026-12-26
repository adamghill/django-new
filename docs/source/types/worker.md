# Worker

Create a Django application for background tasks.

```bash
uvx django-new --worker [name] [folder]
```

## Application Structure

```text
.
├── config
│   ├── __init__.py
│   ├── asgi.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── tests
│   ├── worker
│   │   └── __init__.py
│   └── __init__.py
├── worker
│   ├── migrations
│   │   └── __init__.py
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   └── tasks.py
├── .env
├── .gitignore
├── manage.py
├── pyproject.toml
└── README.md
```

## What's Included

- An empty `worker/tasks.py` for your tasks

There are no views or URLs.

## Next Steps

`django-new` does not choose a task queue, so tasks won't run in the background until one is installed. Popular options:

- [Celery](https://docs.celeryq.dev/en/stable/django/first-steps-with-django.html)
- [Django-Q2](https://django-q2.readthedocs.io/)
- [Huey](https://huey.readthedocs.io/en/latest/contrib.html#django)

Django 6.0 also includes a [tasks framework](https://docs.djangoproject.com/en/stable/topics/tasks/), which defines tasks but needs a separate backend to run them in production.
