"""Path utilities for the Research and Synthesis Agent."""

from pathlib import Path
from typing import Union


# Get the project root directory
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent


def get_project_root() -> Path:
    """Return the project root directory."""
    return PROJECT_ROOT


def resolve_path(path: Union[str, Path], relative_to: Path = None) -> Path:
    """
    Resolve a path to an absolute path.

    If the path is relative, it will be resolved relative to:
    - The provided `relative_to` parameter, or
    - The project root if no `relative_to` is provided

    Args:
        path: The path to resolve (can be string or Path)
        relative_to: The directory to resolve relative paths against

    Returns:
        The resolved absolute Path
    """
    path = Path(path)
    if path.is_absolute():
        return path

    if relative_to is None:
        relative_to = PROJECT_ROOT

    return (relative_to / path).resolve()


def ensure_dir(path: Union[str, Path]) -> Path:
    """
    Ensure a directory exists, creating it if necessary.

    Args:
        path: The directory path to ensure exists

    Returns:
        The Path object of the ensured directory
    """
    path = resolve_path(path)
    path.mkdir(parents=True, exist_ok=True)
    return path


def get_output_path(filename: str) -> Path:
    """
    Get the output path for a file in the output folder.

    Uses the OUTPUT_FOLDER from settings if available,
    otherwise uses the project root / output directory.

    Args:
        filename: The name of the file

    Returns:
        The full Path to the output file
    """
    try:
        from src.config.settings import settings
        output_dir = settings.output_path
    except ImportError:
        output_dir = PROJECT_ROOT / "output"

    ensure_dir(output_dir)
    return output_dir / filename