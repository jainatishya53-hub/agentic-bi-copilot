from contextlib import ExitStack
from functools import lru_cache

from langgraph.checkpoint.mysql.pymysql import PyMySQLSaver

from agentic_bi_copilot.config import get_settings

_connections = ExitStack()


@lru_cache
def get_mysql_checkpointer() -> PyMySQLSaver:
    """Use MySQL for persistent LangGraph workflow checkpoints."""
    return _connections.enter_context(
        PyMySQLSaver.from_conn_string(get_settings().checkpoint_database_url)
    )


def setup_checkpoint_database() -> None:
    get_mysql_checkpointer().setup()


def close_checkpoint_pool() -> None:
    """Close the checkpoint connection and clear the cached saver."""
    _connections.close()
    get_mysql_checkpointer.cache_clear()
