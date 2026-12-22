from django_new.transformer import Runner


def test_install(fake_fs, temp_path, whitenoise_transformation):
    # Create some minimal files
    (temp_path / "pyproject.toml").write_text("""
[project]
dependencies = []
""")

    (temp_path / "settings.py").write_text("""
INSTALLED_APPS = []
MIDDLEWARE = ["django.middleware.security.SecurityMiddleware"]
STORAGES = {}
""")

    runner = Runner(path=temp_path, dry_run=True)

    operations = runner.install(whitenoise_transformation)

    assert operations
    assert len(operations) == 4

    runner = Runner(path=temp_path, dry_run=False)
    runner.install(whitenoise_transformation)

    expected = """
[project]
dependencies = ["whitenoise==6.6.0"]
"""
    actual = (temp_path / "pyproject.toml").read_text()
    assert expected.strip() == actual.strip()

    expected = """INSTALLED_APPS = ["whitenoise.runserver_nostatic"]
MIDDLEWARE = ["django.middleware.security.SecurityMiddleware", "whitenoise.middleware.WhiteNoiseMiddleware"]
STORAGES = {'staticfiles': {'BACKEND': 'whitenoise.storage.CompressedManifestStaticFilesStorage'}}
"""

    actual = (temp_path / "settings.py").read_text()
    assert expected.strip() == actual.strip()
