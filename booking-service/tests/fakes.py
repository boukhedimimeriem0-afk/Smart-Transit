"""A fake database connection so API tests run without PostgreSQL (CI friendly)."""
from contextlib import contextmanager


class FakeConnection:
    """Returns the given rows in order, one per fetchone()/fetchall() call."""

    def __init__(self, rows):
        self.rows = list(rows)
        self.queries = []

    def execute(self, sql, params=None):
        self.queries.append((sql, params))
        return self

    def fetchone(self):
        return self.rows.pop(0)

    def fetchall(self):
        return self.rows.pop(0)


def use_fake_db(monkeypatch, module, rows):
    """Replace module.get_connection with a fake. Returns the fake connection."""
    conn = FakeConnection(rows)

    @contextmanager
    def fake_get_connection():
        yield conn

    monkeypatch.setattr(module, "get_connection", fake_get_connection)
    return conn
