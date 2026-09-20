import re

import pymysql
from flask import g

DB_CONFIGS = {
    "participant": {
        "host": "localhost",
        "user": "participant",
        "password": "3708/B0*D73_7F7285143FE",
        "database": "enigma_game"
    },
    "superviseur": {
        "host": "localhost",
        "user": "superviseur",
        "password": "2591C712F61C964+DF119/3",
        "database": "enigma_game"
    }
}

def get_db(ut="participant")-> pymysql.connections.Connection:
    """Créé un connection dans l'objet g en fonction du profil demandé"""
    attr = f"db_{ut}"
    if attr not in g:
        config = DB_CONFIGS[ut]
        setattr(g, attr, pymysql.connect(
            host=config["host"],
            user=config["user"],
            password=config["password"],
            database=config["database"],
            cursorclass=pymysql.cursors.DictCursor
        ))
    return getattr(g, attr)


def close_db(exception=None):
    """Ferme les connections à la fin de g"""
    for role in ("participant", "superviseur"):
        db = g.pop(f"db_{role}", None)
        if db is not None:
            db.close()
    return



class RequeteNonAutorisee(Exception):
    pass

def valider_requete(sql: str) -> str:
    """Vérifications basiques avant d'envoyer au serveur."""
    sql_nettoyee = sql.strip()

    if not sql_nettoyee:
        raise RequeteNonAutorisee("Requête vide.")

    # Un seul ';'
    corps = sql_nettoyee.rstrip(";")
    if ";" in corps:
        raise RequeteNonAutorisee("Une seule instruction SQL est autorisée.")

    # N'autoriser que les SELECT
    if not re.match(r"^\s*SELECT\s", corps, re.IGNORECASE):
        raise RequeteNonAutorisee("Seules les requêtes SELECT sont autorisées.")

    # Bloquer les mots-clés dangereux même en lecture
    mots_interdits = [
        "INSERT", "UPDATE", "DELETE", "DROP", "ALTER", "CREATE",
        "TRUNCATE", "GRANT", "REVOKE", "INTO OUTFILE", "INTO DUMPFILE",
        "LOAD_FILE", "REPLACE", "CALL", "EXECUTE"
    ]
    for mot in mots_interdits:
        if re.search(rf"\b{re.escape(mot)}\b", corps, re.IGNORECASE):
            raise RequeteNonAutorisee(f"Mot-clé interdit détecté : {mot}")

    return corps

def tentative_db(groupe:str, requete:str):
    """Donne le résultat pour la requête du participant lors de l'énigme et log l'action
    - None est une erreur coté serveur
    - Dict est la réponse de la requete sql
    - Str est une action non autorisée
    """
    logs_tentatives(groupe, requete)
    try:
        sql_validee = valider_requete(requete)
    except RequeteNonAutorisee as e:
        return str(e)

    MAX_ROWS = 250
    connexion = None
    try:
        connexion = get_db("participant")
        with connexion.cursor() as curseur:
            curseur.execute("SET SESSION MAX_EXECUTION_TIME=3000")

            if not re.search(r"\bLIMIT\s+\d+", sql_validee, re.IGNORECASE):
                sql_validee += f" LIMIT {MAX_ROWS}"

            curseur.execute(sql_validee)
            resultats = curseur.fetchmany(MAX_ROWS)


            return {
                "succes": True,
                "colonnes": [desc[0] for desc in curseur.description],
                "lignes": resultats,
                "nombre_lignes": len(resultats),
            }

    except pymysql.err.OperationalError as e:
        code_erreur = e.args[0]
        message = e.args[1] if len(e.args) > 1 else str(e)

        if code_erreur == 3024:
            return {"succes": False, "erreur": "La requête a dépassé le temps limite."}

        return {"succes": False, "erreur": f"Erreur MySQL ({code_erreur}) : {message}"}

    except pymysql.err.ProgrammingError as e:
        # Erreurs de syntaxe SQL, table inconnue, etc.
        code_erreur = e.args[0]
        message = e.args[1] if len(e.args) > 1 else str(e)
        return {"succes": False, "erreur": f"Erreur de syntaxe ({code_erreur}) : {message}"}

    except pymysql.err.InternalError as e:
        return {"succes": False, "erreur": f"Erreur interne MySQL : {str(e)}"}

    except Exception as e:
        return {"succes": False, "erreur": f"Erreur inattendue : {str(e)}"}

    finally:
        if connexion:
            connexion.close()
    return

def logs_tentatives(groupe, requete):
    conn = None
    try:
        conn = get_db("superviseur")
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO utilisation(gr, rq) VALUES (%s, %s)",
            (groupe, requete)
        )
        conn.commit()
        cursor.close()
    except Exception:
        if conn:
            conn.rollback()
    return