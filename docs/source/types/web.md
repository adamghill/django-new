# Web

Create a Django application optimized for a traditional website with server-rendered templates.

```bash
uvx django-new --web [name] [folder]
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
├── static
│   ├── css
│   ├── img
│   └── js
├── tests
│   ├── web
│   │   ├── __init__.py
│   │   └── test_views.py
│   └── __init__.py
├── web
│   ├── migrations
│   │   └── __init__.py
│   ├── templates
│   │   └── web
│   │       └── index.html
│   ├── templatetags
│   │   └── __init__.py
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── urls.py
│   └── views.py
├── .env
├── .gitignore
├── manage.py
├── pyproject.toml
└── README.md
```

## What's Included

- Example HTML template
- A test for the example page, which runs with `uv run pytest`
- Directory for static asset files, e.g. images, css, JavaScript
- Directory for [custom template tags](https://docs.djangoproject.com/en/stable/howto/custom-template-tags/) - small Python functions that can be used in templates

### Templates

Configuration for templates:

- Django template language
- Look for templates in apps
- Context processors
  - `request` - Web request
  - `auth` - User authentication
  - `messages` - Flash messages

### Middleware

Essential middleware for web applications:

- `SecurityMiddleware` - Security headers
- `SessionMiddleware` - Session support
- `CommonMiddleware` - Common HTTP features
- `CsrfViewMiddleware` - CSRF protection
- `AuthenticationMiddleware` - User authentication
- `MessageMiddleware` - Flash messages

### Installed Apps

Pre-installed Django apps:

- `django.contrib.admin` - Admin interface
- `django.contrib.auth` - Authentication
- `django.contrib.contenttypes` - Content types framework
- `django.contrib.sessions` - Session framework
- `django.contrib.messages` - Messaging framework
- `django.contrib.staticfiles` - Static file handling

## Adding a Page

Add a view to `web/views.py`:

```python
def about(request):
    return render(request, "web/about.html")
```

Add its URL to `web/urls.py`:

```python
urlpatterns = [
    path("", views.index, name="index"),
    path("about/", views.about, name="about"),
]
```

Then create the template in `web/templates/web/about.html`.

In a new project, the website is served from `/`. When a website is added to an existing project, its URLs are under the name of the app, e.g. `/new_web/`.

## Static Files

Files in `static/` are served automatically by `runserver`. For example, `static/css/site.css` can be used in a template like this:

```html
{% load static %}
<link rel="stylesheet" href="{% static 'css/site.css' %}">
```

Production needs more configuration, which `django-new` doesn't create. See [how to deploy static files](https://docs.djangoproject.com/en/stable/howto/static-files/deployment/).
