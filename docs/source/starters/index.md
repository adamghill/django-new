# Overview

Use pre-built project templates to quickly start with specific configurations.

## Quick Start

```bash
django-new myproject --starter-kit https://github.com/user/template.git
```

Or use a local template:

```bash
django-new myproject --template /path/to/template
```

## What are Starter Kits?

Starter kits are pre-configured Django project templates that include:

- Custom project structure
- Pre-installed packages
- Configuration files
- Sample code and examples
- Documentation
- Best practices

## Using Starter Kits

### From GitHub

```bash
django-new myproject --starter-kit https://github.com/username/django-template.git
```

### From GitLab

```bash
django-new myproject --starter-kit https://gitlab.com/username/django-template.git
```

### From Local Path

```bash
django-new myproject --template /path/to/local/template
```

### From ZIP Archive

```bash
django-new myproject --template https://example.com/template.zip
```

## Creating a Starter Kit

### Basic Structure

```
my-template/
├── {{project_name}}/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── manage.py
├── requirements.txt
├── README.md
└── .gitignore
```

### Template Variables

Use Django template syntax for dynamic content. Variables are replaced in `.py` files, `pyproject.toml`, and `README.md`. All other files, like HTML templates, are copied without changes.

**settings.py:**
```python
SECRET_KEY = '{{ secret_key }}'
DEBUG = True

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': '{{ project_name }}',
    }
}
```

**README.md:**
```markdown
# {{ project_name }}

Created with django-new

## Setup

pip install -r requirements.txt
python manage.py migrate
```

### Available Variables

These come from Django's [`startproject`](https://docs.djangoproject.com/en/stable/ref/django-admin/#startproject) command:

- `{{ project_name }}` - Project name, e.g. `my_site`
- `{{ camel_case_project_name }}` - Project name in camel case, e.g. `MySite`
- `{{ project_directory }}` - Full path of the new project
- `{{ secret_key }}` - Generated secret key
- `{{ django_version }}` - Version of Django that `django-new` runs on, _not_ the value of `--django`
- `{{ docs_version }}` - Version of the Django documentation, e.g. `5.2`

Any other variable is left blank, and `django-new` shows a warning. Use the [`default`](https://docs.djangoproject.com/en/stable/ref/templates/builtins/#default) filter, e.g. `{{ author|default:"me" }}`, to set a value and avoid the warning.

`--python` and `--django` are only used when the starter doesn't have a `pyproject.toml`.

## Example Starter Kits

### SaaS Template

A complete SaaS application template:

```bash
django-new myapp --starter-kit https://github.com/example/django-saas-template.git
```

Includes:
- User authentication and profiles
- Subscription management
- Payment integration (Stripe)
- Email templates
- Admin dashboard
- API endpoints

### E-commerce Template

An e-commerce platform template:

```bash
django-new myshop --starter-kit https://github.com/example/django-shop-template.git
```

Includes:
- Product catalog
- Shopping cart
- Checkout process
- Order management
- Payment gateway
- Inventory tracking

### Blog Template

A blog/CMS template:

```bash
django-new myblog --starter-kit https://github.com/example/django-blog-template.git
```

Includes:
- Post management
- Categories and tags
- Comments system
- RSS feeds
- SEO optimization
- Social sharing

## Template Configuration

### template.json

Add a configuration file to your template:

```json
{
  "name": "Django SaaS Template",
  "description": "A complete SaaS application template",
  "version": "1.0.0",
  "author": "Your Name",
  "license": "MIT",
  "variables": {
    "database": {
      "type": "choice",
      "choices": ["postgresql", "mysql", "sqlite"],
      "default": "postgresql"
    },
    "use_celery": {
      "type": "boolean",
      "default": true
    }
  }
}
```

### Post-Generation Hooks

Add a `hooks.py` file for post-generation tasks:

```python
def post_generate(project_path, context):
    """Run after project generation."""
    # Install dependencies
    subprocess.run(['pip', 'install', '-r', 'requirements.txt'])
    
    # Run migrations
    subprocess.run(['python', 'manage.py', 'migrate'])
    
    # Create superuser
    print("Creating superuser...")
```

## Sharing Your Template

### 1. Create a Repository

```bash
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/username/template.git
git push -u origin main
```

### 2. Add Documentation

Create a comprehensive README:

```markdown
# My Django Template

## Features
- Feature 1
- Feature 2

## Usage
\`\`\`bash
django-new myproject --starter-kit https://github.com/username/template.git
\`\`\`

## Configuration
...
```

### 3. Tag Releases

```bash
git tag -a v1.0.0 -m "Version 1.0.0"
git push origin v1.0.0
```

### 4. Add License

Include a LICENSE file (MIT, Apache, etc.)

## Best Practices

### 1. Keep It Simple

- Don't include too many dependencies
- Provide clear documentation
- Use sensible defaults

### 2. Make It Configurable

- Use template variables
- Provide configuration options
- Allow customization

### 3. Include Examples

- Sample models
- Example views
- Test cases
- Documentation

### 4. Test Your Template

```bash
# Test template generation
django-new test-project --template ./my-template

# Verify it works
cd test-project
python manage.py runserver
```

### 5. Version Your Template

- Use semantic versioning
- Tag releases
- Maintain changelog

## Community Templates

### Finding Templates

- GitHub: Search for "django-new-template"
- GitLab: Browse Django templates
- Community forums
- Django packages

### Contributing

Share your templates with the community:

1. Create a useful template
2. Add comprehensive documentation
3. Test thoroughly
4. Share on GitHub/GitLab
5. Submit to django-new registry

## Troubleshooting

### Template Not Found

```bash
# Verify URL is accessible
curl -I https://github.com/user/template.git

# Try with full URL
django-new myproject --template https://github.com/user/template/archive/main.zip
```

### Variable Not Replaced

Ensure you're using correct syntax:

```python
# Correct
SECRET_KEY = '{{ secret_key }}'

# Incorrect
SECRET_KEY = '{ secret_key }'
```

### Post-Generation Errors

Check `hooks.py` for errors:

```python
def post_generate(project_path, context):
    try:
        # Your code
        pass
    except Exception as e:
        print(f"Error: {e}")
```

## Next Steps

- Create your own starter kit
- Explore community templates
- Contribute to existing templates
- Share your templates
