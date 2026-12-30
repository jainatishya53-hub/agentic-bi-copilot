from agentic_bi_copilot.database.connection import database_connection


def test_application_connects_as_readonly_user() -> None:
    with (
        database_connection() as connection,
        connection.cursor(dictionary=True) as cursor,
    ):
        cursor.execute("""
            SELECT CURRENT_USER() AS user_name, DATABASE() AS database_name,
                   @@session.transaction_read_only AS read_only,
                   @@session.max_execution_time AS statement_timeout
        """)
        result = cursor.fetchone()

    assert result["user_name"].split("@")[0] == "bi_reader"
    assert result["database_name"] == "bi_copilot"
    assert result["read_only"] == 1
    assert result["statement_timeout"] == 5000
