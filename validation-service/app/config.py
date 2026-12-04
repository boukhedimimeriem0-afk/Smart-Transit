"""Service configuration, read only from environment variables.

No value here is a real secret: the password must come from .env (Docker Compose)
or a Kubernetes Secret.
"""
import os

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "5432"))
DB_NAME = os.getenv("DB_NAME", "transit")
DB_USER = os.getenv("DB_USER", "transit")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")

# Address of the Booking Service: service name in Docker Compose and Kubernetes.
BOOKING_SERVICE_URL = os.getenv("BOOKING_SERVICE_URL", "http://localhost:8000").rstrip("/")
BOOKING_TIMEOUT_SECONDS = float(os.getenv("BOOKING_TIMEOUT_SECONDS", "3"))


def database_dsn() -> str:
    """Connection string for psycopg."""
    return (
        f"host={DB_HOST} port={DB_PORT} dbname={DB_NAME} "
        f"user={DB_USER} password={DB_PASSWORD}"
    )
