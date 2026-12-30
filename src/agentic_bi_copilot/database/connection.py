from collections.abc import Iterator
from contextlib import contextmanager
from urllib.parse import unquote, urlsplit

import mysql.connector
from mysql.connector.abstracts import MySQLConnectionAbstract

from agentic_bi_copilot.config import get_settings


def connect_mysql(url: str) -> MySQLConnectionAbstract:
    """Connect using a mysql:// URL."""
    parsed = urlsplit(url)
    if parsed.scheme != "mysql" or not parsed.hostname or not parsed.path.strip("/"):
        raise ValueError("Expected mysql://user:password@host:port/database")
    return mysql.connector.connect(
        host=parsed.hostname,
        port=parsed.port or 3306,
        user=unquote(parsed.username or ""),
        password=unquote(parsed.password or ""),
        database=unquote(parsed.path.strip("/")),
    )


@contextmanager
def database_connection() -> Iterator[MySQLConnectionAbstract]:
    """Open a read-only analytics session."""
    settings = get_settings()
    with connect_mysql(settings.database_url) as connection:
        with connection.cursor() as cursor:
            cursor.execute("SET SESSION TRANSACTION READ ONLY")
            cursor.execute(
                "SET SESSION max_execution_time = %s",
                (settings.sql_statement_timeout_ms,),
            )
        yield connection


@contextmanager
def history_connection() -> Iterator[MySQLConnectionAbstract]:
    """Open a separate session for workflow history."""
    with connect_mysql(get_settings().checkpoint_database_url) as connection:
        yield connection
