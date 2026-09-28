import time
from dataclasses import dataclass
from typing import Any

import sqlparse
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

def is_safe_select(user_sql: str) -> tuple[bool, str]:
    """
    Nourane, je te laisse utiliser le return False + message pour lever exception dans ta fonction globale.
    False, message détaillant l'erreur.
    True, requete sans les mots clefs interdits permet d'éviter toutes ces formes de rq :

    SHOW VARIABLES LIKE '%version%';
    SHOW VARIABLES LIKE 'hostname';
    SHOW VARIABLES LIKE 'port';
    SHOW VARIABLES LIKE 'sql_mode';
    SHOW DATABASES;
    SHOW GRANTS;
    SHOW FULL PROCESSLIST;
    DESC enqueteurs;
    DESCRIBE enqueteurs;
    EXPLAIN select 1;
    """
    rq_parse = sqlparse.parse(user_sql)
    if len(rq_parse) != 1:
        return False, "Une seule requête à la fois."

    rq = rq_parse[0]
    rq_type = rq.get_type()

    if rq_type != "SELECT":
        return False, "Seules les requêtes SELECT sont autorisées."

    premier_mot = rq.token_first(skip_cm=True)
    if premier_mot and premier_mot.value.upper() in ("SHOW", "DESCRIBE", "DESC", "EXPLAIN"):
        return False, "Cette commande n'est pas autorisée dans ce jeu."

    return True, ""

def validate_query(query: str) -> str:
    """Valide la syntaxe avant de l'éxécuter."""
    cleaned = query.strip()
    if not cleaned:
        raise SandboxSecurityError("La requête SQL ne peut pas être vide.")

    # Interdiction des requêtes enchaînées
    statement = cleaned.rstrip(";")
    verification = is_safe_select(statement)

    if verification[0]==False:
        raise SandboxSecurityError(verification[1])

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
    log_stmt = text(
        f"INSERT INTO {table_rq} (gr, rq) VALUES (:group_name, :query_text)"
    )
    with engine_supervisor.begin() as conn:
        conn.execute(
            log_stmt,
            {"group_name": user, "query_text": query},
        )
        conn.close()

    clean_sql = validate_query(query)

    start_time = time.perf_counter()

    with engine_user.connect() as conn:
        try:
            conn.execute(text("SET TRANSACTION READ ONLY"))
            
            # Note : la variable max_execution_time peut dépendre selon la version de MySQL
            # La variable équivalente est max_statement_time = timeout_seconds (et non ms)
            # MariaDB utilise max_statement_time, en secondes, contrairement à MySQL.
            timeout_seconds = float(timeout_seconds)
            conn.execute(text(f"SET SESSION max_statement_time = {timeout_seconds}"))
            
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