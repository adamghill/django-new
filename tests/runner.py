from typer.testing import CliRunner


class Runner(CliRunner):
    """Show the traceback of unexpected errors.

    `CliRunner(catch_exceptions=False)` only works with older versions of `typer`, but `invoke` has always had it.
    """

    def invoke(self, *args, **kwargs):
        return super().invoke(*args, **{"catch_exceptions": False, **kwargs})
