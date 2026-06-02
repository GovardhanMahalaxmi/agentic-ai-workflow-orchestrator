"""
Oracle DB Query Tool — safe read-only SQL execution against Oracle Database.
Enforces SELECT-only queries for agent safety.
"""
import logging
from langchain_core.tools import tool
from backend.core.config import settings

logger = logging.getLogger(__name__)


def get_db_query_tool():
    """Returns Oracle DB query tool with read-only enforcement."""

    @tool
    def oracle_db_query(sql: str) -> str:
        """
        Execute a read-only SQL query against Oracle Database.
        Only SELECT statements are permitted.
        Returns query results as formatted text.
        """
        sql_clean = sql.strip().upper()
        if not sql_clean.startswith("SELECT"):
            return "ERROR: Only SELECT queries are permitted for safety."

        try:
            import oracledb
            connection = oracledb.connect(
                user=settings.ORACLE_DB_USER,
                password=settings.ORACLE_DB_PASSWORD,
                dsn=settings.ORACLE_DB_DSN,
            )
            cursor = connection.cursor()
            cursor.execute(sql.strip())
            columns = [col[0] for col in cursor.description]
            rows = cursor.fetchmany(50)  # limit to 50 rows
            cursor.close()
            connection.close()

            if not rows:
                return "Query executed successfully. No rows returned."

            # Format as readable table
            header = " | ".join(columns)
            separator = "-" * len(header)
            result_rows = [" | ".join(str(v) for v in row) for row in rows]
            result = "\n".join([header, separator] + result_rows)
            return f"Results ({len(rows)} rows):\n{result}"

        except Exception as e:
            logger.error(f"DB query error: {e}")
            return f"Query failed: {str(e)}"

    return oracle_db_query
