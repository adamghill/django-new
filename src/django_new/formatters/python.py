import shutil
import subprocess
from logging import getLogger
from pathlib import Path

logger = getLogger(__name__)


def format_string(content: str) -> str:
    """
    Format Python code string using ruff or black via stdin.
    Fails gracefully by returning the original content if no formatter is found or fails.

    Args:
        content: Python code to format

    Returns:
        Formatted code string or original content if formatting fails
    """
    # Try ruff first
    ruff_path = shutil.which("ruff")
    if ruff_path:
        try:
            result = subprocess.run(  # noqa: S603 - the path is from `which` and there is no shell
                [ruff_path, "format", "-"],
                check=False,
                input=content,
                capture_output=True,
                text=True,
            )

            if result.returncode == 0:
                return result.stdout
        except (OSError, UnicodeError) as e:
            logger.warning(f"Ruff format failed: {e}")

    # Fallback to black
    black_path = shutil.which("black")
    if black_path:
        try:
            result = subprocess.run(  # noqa: S603 - the path is from `which` and there is no shell
                [black_path, "-"],
                check=False,
                input=content,
                capture_output=True,
                text=True,
            )

            if result.returncode == 0:
                return result.stdout
        except (OSError, UnicodeError) as e:
            logger.warning(f"Black format failed: {e}")

    return content


def format_path(path: Path) -> None:
    """
    Format Python code file using ruff or black.
    Fails gracefully if no formatter is found or fails.

    Args:
        path: Path to Python file to format
    """
    # Try ruff first
    ruff_path = shutil.which("ruff")
    if ruff_path:
        try:
            subprocess.run(  # noqa: S603 - the path is from `which` and there is no shell
                [ruff_path, "format", str(path)],
                check=False,
                capture_output=True,
                text=True,
            )
            return
        except (OSError, UnicodeError) as e:
            logger.warning(f"Ruff format failed: {e}")

    # Fallback to black
    black_path = shutil.which("black")
    if black_path:
        try:
            subprocess.run(  # noqa: S603 - the path is from `which` and there is no shell
                [black_path, str(path)],
                check=False,
                capture_output=True,
                text=True,
            )
        except (OSError, UnicodeError) as e:
            logger.warning(f"Black format failed: {e}")
