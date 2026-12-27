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

- An example task in `worker/tasks.py`, for new projects that use Django 6.0 or newer

```python
from django.tasks import task


@task
def add(a, b):
    return a + b
```

`tasks.py` is empty when:

- `django-new` runs on Python 3.11, which Django 6.0 doesn't support
- `--django` excludes the version of Django that `django-new` runs on, e.g. `--django ">=5.2,<6"`
- the worker is added to an existing project

New projects allow Python 3.11 and Django 5.2 by default, but the example doesn't work with them. Use `--python ">=3.12" --django ">=6.0"` to require versions that have `django.tasks`.

There are no views or URLs.

## Next Steps

Django 6.0 and newer include a [Tasks framework](https://docs.djangoproject.com/en/stable/topics/tasks/) to define tasks and add them to a queue. For example, `add.enqueue(1, 2)` adds the example task to the queue. By default, Django runs it immediately instead of in the background, so production needs a backend that has a worker. `django-new` does not choose one. Some options:

- [django-tasks-db](https://github.com/RealOrangeOne/django-tasks-db) stores tasks in the database
- [django-tasks-rq](https://github.com/RealOrangeOne/django-tasks-rq) uses [RQ](https://python-rq.org/) and Redis
- [django-ox](https://github.com/oxpull/django-ox) stores tasks in the database, and requires Python 3.12 or newer

For older versions of Django, [django-tasks](https://github.com/RealOrangeOne/django-tasks) provides the same framework. Import `task` from `django_tasks` instead of `django.tasks`.

There are also task queues with their own way to define tasks, like [Celery](https://docs.celeryq.dev/en/stable/django/first-steps-with-django.html), [Django-Q2](https://django-q2.readthedocs.io/), and [Huey](https://huey.readthedocs.io/en/latest/contrib.html#django).

Django's [community ecosystem](https://www.djangoproject.com/community/ecosystem/#tasks) page has more packages for background tasks.
