from sqlalchemy import text
from werkzeug.security import generate_password_hash, check_password_hash

from app.data import bdd_connexion


def verifier_connexion(identifiant:str, mdp_saisi:str) -> bool:
    """vérifie le mdp donné pour l'utilisateur donné"""
    identifiant = identifiant.strip()
    try:
        engine = bdd_connexion.get_superviseur_engine()
        with engine.connect() as conn:
            row = conn.execute(
                text(
                "SELECT statut, mdp FROM groupes WHERE nom = :nom"),
                {"nom": identifiant}
            )
            result = row.fetchone()
            print(result)

            if result is None or result.statut == "INACTIF":
                return False
            if check_password_hash(result.mdp, mdp_saisi):
                return True
            return False
    except Exception as e:
        print(e)
        return False

def insertion_groupe(nb:int):
    """Insertion des groupes utilisateurs (participants) et des administrateurs (superviseurs)"""
    try:
        engine = bdd_connexion.get_superviseur_engine()
        with engine.connect() as conn:
            for i in range (1, nb+1):
                conn.execute(
                    text(
                    "INSERT INTO groupes(nom, mdp, statut, type) VALUES (:nom, :mdp, :statut, :type)"),
                        {
                            "nom" : "groupe_" + str(i),
                            "mdp" : generate_password_hash("groupe_" + str(i)),
                            "statut" : "ACTIF",
                            "type" : "PARTICIPANT",
                        }
                )

            for p in ["Nourane", "Daniel", "Gabriel"]:
                conn.execute(
                    text(
                    "INSERT INTO groupes(nom, mdp, statut, type) VALUES (:nom, :mdp, :statut, :type)"),
                        {
                            "nom" : p,
                            "mdp" : generate_password_hash("Integration2026/"),
                            "statut" : "ACTIF",
                            "type" : "SUPERVISEUR",
                        }
                )
            conn.commit()
    except Exception as e:
        print(e)
    return


def get_profil(identifiant:str) -> str|None:
    """Donne le profil pour l'identifiant donné, None si compte Inactif, Inexistant, Erreur"""
    identifiant = identifiant.strip()
    try:
        engine = bdd_connexion.get_superviseur_engine()
        with engine.connect() as conn:
            row = conn.execute(
                text(
                "SELECT statut, type FROM groupes WHERE nom = :nom"),
                {"nom": identifiant}
            )
            result = row.fetchone()
            print(result)

            if result is None or result.statut == "INACTIF":
                return None
            if result.type:
                return result.type
            return None
    except Exception as e:
        print(e)
        return None