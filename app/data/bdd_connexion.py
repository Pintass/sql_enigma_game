from urllib.parse import quote_plus
import os

from sqlalchemy import create_engine, Engine
from sqlalchemy.pool import NullPool

DB_CONFIGS = {
    "PARTICIPANT": {
        "host": os.getenv("DB_HOST", "localhost"),
        "port": os.getenv("DB_PORT", "3306"),
        "user": os.getenv("DB_PARTICIPANT_USER", "participant"),
        "password": os.getenv("DB_PARTICIPANT_PASSWORD", "3708/B0*D73_7F7285143FE"),
        "database": os.getenv("DB_NAME", "enigma_game")
    },
    "SUPERVISEUR": {
        "host": os.getenv("DB_HOST", "localhost"),
        "port": os.getenv("DB_PORT", "3306"),
        "user": os.getenv("DB_SUPERVISOR_USER", "superviseur"),
        "password": os.getenv("DB_SUPERVISOR_PASSWORD", "2591C712F61C964+DF119/3"),
        "database": os.getenv("DB_NAME", "enigma_game")
    }
}

def cree_mysql_url(profil:str) -> str:
    """Cree la chaine de connexion à mysql en fonction du profil"""
    config = DB_CONFIGS[profil]
    host = config["host"]
    user = config["user"]
    password = config["password"]
    database = config["database"]
    port = config["port"]
    return f"mysql+pymysql://{user}:{quote_plus(password)}@{host}:{port}/{database}"


def cree_engine(url:str) -> Engine:
    """Cree l'engine en fonction de l'url de connexion"""
    return create_engine(
        url,
        poolclass=NullPool,
        pool_pre_ping=True
    )

participant_engine = cree_engine(cree_mysql_url("PARTICIPANT"))
superviseur_engine = cree_engine(cree_mysql_url("SUPERVISEUR"))

def get_participant_engine() -> Engine:
    """Donne l'engine de profil participant"""
    return participant_engine

def get_superviseur_engine() -> Engine:
    """Donne l'engine de profil superviseur"""
    return superviseur_engine

def del_engines() -> None:
    """Ferme les engines participant et superviseur"""
    participant_engine.dispose()
    superviseur_engine.dispose()