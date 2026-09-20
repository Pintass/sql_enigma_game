from flask import session
from werkzeug.security import generate_password_hash, check_password_hash

from app.data import gestion_db


def verifier_connexion(identifiant:str, mdp_saisi:str) -> bool:
    """vérifie le mdp donné pour l'utilisateur donné"""

    conn = None
    try:
        conn = gestion_db.get_db("superviseur")
        cursor = conn.cursor()
        cursor.execute(
            "SELECT statut, mdp, type FROM groupes WHERE nom = %s",
            (identifiant,)
        )
        result = cursor.fetchone()
        cursor.close()

        if result is None or result["statut"] == "INACTIF":
            return False
        if check_password_hash(result["mdp"], mdp_saisi):
            session["role"] = result["type"]
            return True
        return False
    except:
        return False

def insertion_groupe(nb:int):
    """Insertion des groupes utilisateurs (participants) et des administrateurs (superviseurs)"""
    conn = gestion_db.get_db("superviseur")
    cursor = conn.cursor()
    for i in range (1, nb+1):
        cursor.execute(
            "INSERT INTO groupes VALUES (%s, %s, %s, %s)",
            ("groupe_" + str(i), generate_password_hash("groupe_" + str(i)), "ACTIF", "PARTICIPANT"),
        )

    for p in ["Nourane", "Daniel", "Gabriel"]:
        cursor.execute(
            "INSERT INTO groupes VALUES (%s, %s, %s, %s)",
            (p , generate_password_hash("Integration2026"), "ACTIF", "SUPERVISEUR"),
        )

    conn.commit()
    cursor.close()
    return