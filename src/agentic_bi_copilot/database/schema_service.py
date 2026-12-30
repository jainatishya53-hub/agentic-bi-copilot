from dataclasses import dataclass

from agentic_bi_copilot.database.connection import database_connection
from agentic_bi_copilot.security.sql_validator import ALLOWED_TABLES

TABLE_DESCRIPTIONS = {
    "regions": "Geographic sales regions.",
    "customers": "Customers assigned to a region and business segment.",
    "products": "Products with category and current list price.",
    "orders": "Order headers. Only completed orders count as revenue.",
    "order_items": (
        "Products sold in each order, including quantity and sale-time price."
    ),
    "monthly_targets": "Monthly revenue target for each region.",
}


BUSINESS_RULES = (
    "Revenue equals SUM(order_items.quantity * order_items.unit_price).",
    "Only orders with status = 'completed' count toward revenue.",
    (
        "The orders.status column contains exactly 'completed' and "
        "'cancelled'. Use 'cancelled' with two l characters."
    ),
    "The dataset ends on 2026-07-31.",
    "The last six complete months are 2026-02-01 through 2026-07-31.",
    "An unusual decline is a month-over-month revenue change below -25%.",
)


@dataclass(frozen=True, slots=True)
class ColumnSchema:
    """Describe one database column."""

    name: str
    data_type: str
    nullable: bool
    primary_key: bool


@dataclass(frozen=True, slots=True)
class TableSchema:
    """Describe one allowed database table."""

    name: str
    description: str
    columns: tuple[ColumnSchema, ...]


@dataclass(frozen=True, slots=True)
class TableRelationship:
    """Describe a foreign-key relationship between two tables."""

    source_table: str
    source_column: str
    target_table: str
    target_column: str


def list_tables() -> tuple[str, ...]:
    """Return approved tables visible in the current database."""
    with database_connection() as connection, connection.cursor() as cursor:
        cursor.execute(
            "SELECT TABLE_NAME FROM information_schema.TABLES WHERE TABLE_SCHEMA = DATABASE()"
        )
        return tuple(sorted({row[0] for row in cursor.fetchall()} & ALLOWED_TABLES))


def _normalize_table_name(table_name: str) -> str:
    return table_name.strip().lower()


def get_table_schema(table_name: str) -> TableSchema:
    normalized_name = _normalize_table_name(table_name)
    if normalized_name not in ALLOWED_TABLES:
        raise ValueError(f"Table is not allowed: {table_name}")
    with (
        database_connection() as connection,
        connection.cursor(dictionary=True) as cursor,
    ):
        cursor.execute(
            """SELECT COLUMN_NAME, COLUMN_TYPE, IS_NULLABLE, COLUMN_KEY
            FROM information_schema.COLUMNS
            WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = %s
            ORDER BY ORDINAL_POSITION""",
            (normalized_name,),
        )
        columns = tuple(
            ColumnSchema(
                row["COLUMN_NAME"],
                row["COLUMN_TYPE"],
                row["IS_NULLABLE"] == "YES",
                row["COLUMN_KEY"] == "PRI",
            )
            for row in cursor.fetchall()
        )
    if not columns:
        raise ValueError(f"Table does not exist: {table_name}")
    return TableSchema(normalized_name, TABLE_DESCRIPTIONS[normalized_name], columns)


def get_table_relationships() -> tuple[TableRelationship, ...]:
    with database_connection() as connection, connection.cursor() as cursor:
        cursor.execute(
            """SELECT TABLE_NAME, COLUMN_NAME, REFERENCED_TABLE_NAME,
                      REFERENCED_COLUMN_NAME
               FROM information_schema.KEY_COLUMN_USAGE
               WHERE TABLE_SCHEMA = DATABASE()
                 AND REFERENCED_TABLE_SCHEMA = DATABASE()
               ORDER BY TABLE_NAME, COLUMN_NAME"""
        )
        return tuple(
            TableRelationship(*row)
            for row in cursor.fetchall()
            if row[0] in ALLOWED_TABLES and row[2] in ALLOWED_TABLES
        )


def _select_tables(
    selected_tables: tuple[str, ...] | None,
    available_tables: set[str],
) -> set[str]:
    """Choose and validate the tables used in the schema context."""

    if selected_tables is None:
        return available_tables

    requested_tables = {_normalize_table_name(table) for table in selected_tables}

    unknown_tables = requested_tables - available_tables

    if unknown_tables:
        names = ", ".join(sorted(unknown_tables))
        raise ValueError(f"Unknown or disallowed tables: {names}")

    return requested_tables


def _format_column(column: ColumnSchema) -> str:
    """Format one column for the text schema context."""

    attributes: list[str] = []

    if column.primary_key:
        attributes.append("primary key")

    if not column.nullable:
        attributes.append("not null")

    suffix = ""

    if attributes:
        suffix = f" ({', '.join(attributes)})"

    return f"- {column.name}: {column.data_type}{suffix}"


def _add_table_details(
    lines: list[str],
    requested_tables: set[str],
) -> None:
    """Add table and column details to the context."""

    for table_name in sorted(requested_tables):
        table_schema = get_table_schema(table_name)

        lines.append(f"{table_schema.name}: {table_schema.description}")

        for column in table_schema.columns:
            lines.append(_format_column(column))


def _add_relationships(
    lines: list[str],
    requested_tables: set[str],
) -> None:
    """Add relationships between the selected tables."""

    for relationship in get_table_relationships():
        source_is_selected = relationship.source_table in requested_tables
        target_is_selected = relationship.target_table in requested_tables

        if source_is_selected and target_is_selected:
            lines.append(
                f"- {relationship.source_table}."
                f"{relationship.source_column} -> "
                f"{relationship.target_table}."
                f"{relationship.target_column}"
            )


def build_schema_context(
    selected_tables: tuple[str, ...] | None = None,
) -> str:
    """Build the database information given to the language model."""

    available_tables = set(list_tables())
    requested_tables = _select_tables(
        selected_tables,
        available_tables,
    )

    lines = [
        "Database dialect: MySQL",
        "",
        "Business rules:",
    ]

    lines.extend(f"- {rule}" for rule in BUSINESS_RULES)
    lines.extend(("", "Tables:"))

    _add_table_details(lines, requested_tables)

    lines.extend(("", "Relationships:"))
    _add_relationships(lines, requested_tables)

    return "\n".join(lines)
