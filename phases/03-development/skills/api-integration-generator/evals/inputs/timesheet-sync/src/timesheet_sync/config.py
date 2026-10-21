import os


def env(name: str) -> str:
    """Read a required environment variable (secrets never live in code)."""
    value = os.environ.get(name)
    if not value:
        raise RuntimeError(f"Missing environment variable {name}")
    return value
