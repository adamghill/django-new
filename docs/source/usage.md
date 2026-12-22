# Usage

```{note}
`django-new` is designed to be used with `uv`.

1. Install [`uv`](https://docs.astral.sh/uv/getting-started/installation/) if you haven't already.
2. `uv self update` to ensure you have the latest version of `uv`.
```

```bash
uvx django-new [--api | --data | --web | --worker] [name] [folder]
```

## Interactive mode

When no arguments are provided, `django-new` will prompt you for the application name and folder location.

```bash
uvx django-new
```

## Use cases

- [API](use-cases/api.md)
- [Data-only](use-cases/data.md)
- [Website](use-cases/web.md)
- [Worker](use-cases/worker.md)
- [Minimal](minimal.md)
- [Starters](starters/index.md)
- [Project-only](project.md)
- [App-only](app.md)
- [Install package](installs/index.md)