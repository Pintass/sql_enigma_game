import time
from dataclasses import dataclass
from typing import Any

from sqlalchemy import Engine, text
from sqlalchemy.exc import OperationalError


class SandboxSecurityError(Exception):
    """Se lève en cas de commande ou syntaxe non autorisée dans la requête."""


class SandboxTimeoutError(Exception):
    """Se lève en cas de dépassement du temps d'exécution MySQL."""


@dataclass(frozen=True)
class QueryResult:
    columns: list[str]
    rows: list[list[Any]]
    row_count: int
    truncated: bool
    execution_time_ms: float


def validate_query(query: str) -> str:
    """Valide la syntaxe avant de l'éxécuter."""
    cleaned = query.strip()
    if not cleaned:
        raise SandboxSecurityError("La requête SQL ne peut pas être vide.")

    # Interdiction des requêtes enchaînées
    statement = cleaned.rstrip(";")
    if ";" in statement:
        raise SandboxSecurityError("L'exécution de requêtes multiples n'est pas autorisée.")

    # Mots-clés interdits
    forbidden = {
        "ALTER", "DROP", "TRUNCATE", "RENAME", "CREATE",
        "INSERT", "UPDATE", "DELETE", "REPLACE",
        "GRANT", "REVOKE", "LOCK", "UNLOCK",
        "INTO OUTFILE", "INTO DUMPFILE", "LOAD DATA"
    }
    
    upper_query = statement.upper()
    for word in forbidden:
        if f" {word} " in f" {upper_query} ":
            raise SandboxSecurityError(f"L'instruction ou directive '{word}' est strictement interdite.")

    return statement


def execute_sandbox_query(engine_user : Engine, engine_supervisor : Engine, query, user, timeout_seconds = 5.0, max_rows = 50, table_rq = "utilisation"):
    """Exécute une requête SQL en lecture seule sur MySQL via SQLAlchemy."""
<<<<<<< HEAD
    log_stmt = text(
        f"INSERT INTO {table_rq} (gr, rq) VALUES (:group_name, :query_text)"
    )
    with engine_supervisor.begin() as conn:
        conn.execute(
            log_stmt,
            {"group_name": user, "query_text": query},
        )
=======
    stmt = insert(table_rq).values(gr=user, rq=query)
    with engine_supervisor.connect() as conn:
        conn.execute(stmt)
>>>>>>> 918afc11a3569235b863616c4e4dd7b05c161e7c

    clean_sql = validate_query(query)
    timeout_ms = int(timeout_seconds * 1000)

    start_time = time.perf_counter()

    with engine_user.connect() as conn:
        try:
            conn.execute(text("SET TRANSACTION READ ONLY"))
            
            # Note : la variable max_execution_time peut dépendre selon la version de MySQL
            # La variable équivalente est max_statement_time = timeout_seconds (et non ms)
            conn.execute(text(f"SET SESSION max_execution_time = {timeout_ms}"))
            
            cursor_result = conn.execute(text(clean_sql))

            if not cursor_result.returns_rows:
                columns = []
                rows = []
                truncated = False
            else:
                columns = list(cursor_result.keys())
                fetched = cursor_result.fetchmany(max_rows + 1)
                truncated = len(fetched) > max_rows
                rows = [list(row) for row in fetched[:max_rows]]

            time_ms = round((time.perf_counter() - start_time) * 1000, 2)

            return QueryResult(
                columns=columns,
                rows=rows,
                row_count=len(rows),
                truncated=truncated,
                execution_time_ms=time_ms,
            )

        except OperationalError as exc:
            err_msg = str(exc).lower()
            if "interrupted" in err_msg or "timeout" in err_msg:
                raise SandboxTimeoutError(
                    f"Temps maximal d'exécution dépassé ({timeout_seconds} s)."
                ) from exc
            raise
        finally:
            conn.rollback()