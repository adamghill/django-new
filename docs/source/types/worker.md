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

Django 6.0 and newer include a [Tasks framework](https://docs.djangoproject.com/en/stable/topics/tasks/) to define tasks and add them to a queue. For example, in `worker/tasks.py`:

```python
from django.tasks import task


@task
def add(a, b):
    return a + b
```

`add.enqueue(1, 2)` adds the task to the queue. By default, Django runs it immediately instead of in the background, so production needs a backend that has a worker. `django-new` does not choose one. Some options:

- [django-tasks-db](https://github.com/RealOrangeOne/django-tasks-db) stores tasks in the database
- [django-tasks-rq](https://github.com/RealOrangeOne/django-tasks-rq) uses [RQ](https://python-rq.org/) and Redis
- [django-ox](https://github.com/oxpull/django-ox) stores tasks in the database, and requires Python 3.12 or newer

For older versions of Django, [django-tasks](https://github.com/RealOrangeOne/django-tasks) provides the same framework. Import `task` from `django_tasks` instead of `django.tasks`.

There are also task queues with their own way to define tasks, like [Celery](https://docs.celeryq.dev/en/stable/django/first-steps-with-django.html), [Django-Q2](https://django-q2.readthedocs.io/), and [Huey](https://huey.readthedocs.io/en/latest/contrib.html#django).

Django's [community ecosystem](https://www.djangoproject.com/community/ecosystem/#tasks) page has more packages for background tasks.
