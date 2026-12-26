# API

Create a Django application that serves an API.

```bash
uvx django-new --api [name] [folder]
```

## Application Structure

```text
.
├── api
│   ├── migrations
│   │   └── __init__.py
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── urls.py
│   └── views.py
├── config
│   ├── __init__.py
│   ├── asgi.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── tests
│   ├── api
│   │   ├── __init__.py
│   │   └── test_views.py
│   └── __init__.py
├── .env
├── .gitignore
├── manage.py
├── pyproject.toml
└── README.md
```

## What's Included

- An example view that returns JSON at `/api/`
- A test for the example view, which runs with `uv run pytest`
- A temporary redirect from `/` to `/api/`, which can be replaced in `config/urls.py`

```python
from django.http import JsonResponse


def index(request):
    return JsonResponse({"message": "Hello from api!"})
```

When an API is added to an existing project, its URLs are under the name of the app, e.g. `/new_api/`, and there is no redirect.

With `--minimal`, the example view is at `/`.

## Next Steps

`django-new` does not choose an API framework. Plain Django views are enough for a small API, but a framework helps with validation, authentication, and interactive documentation. Popular options:

- [Django REST framework](https://www.django-rest-framework.org/tutorial/quickstart/), with [drf-spectacular](https://drf-spectacular.readthedocs.io/) for OpenAPI documentation
- [Django Ninja](https://django-ninja.dev/tutorial/), which includes OpenAPI documentation

Django's [community ecosystem](https://www.djangoproject.com/community/ecosystem/#api-development) page has more packages for APIs, authentication, background tasks, and other features.

If the API is called by a browser from a different domain, it will also need [django-cors-headers](https://github.com/adamchainz/django-cors-headers).
