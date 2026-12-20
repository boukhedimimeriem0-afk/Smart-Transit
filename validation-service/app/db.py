"""Database access for the Validation Service (PostgreSQL via psycopg 3)."""
from contextlib import contextmanager

import psycopg
from psycopg.rows import dict_row

from app import config


@contextmanager
def get_connection():
    """Open a connection, commit on success, roll back on error, always close."""
    conn = psycopg.connect(config.database_dsn(), row_factory=dict_row, connect_timeout=5)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
