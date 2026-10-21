import pytest

from timesheet_sync.config import env


def test_env_missing(monkeypatch):
    monkeypatch.delenv("NOPE", raising=False)
    with pytest.raises(RuntimeError):
        env("NOPE")
