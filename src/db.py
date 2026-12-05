import os
import oracledb
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    """Ouvre et retourne une connexion Oracle, ou None en cas d'échec."""
    try:
        dsn = oracledb.makedsn(
            os.getenv("DB_HOST", "localhost"),
            int(os.getenv("DB_PORT", "1521")),
            service_name=os.getenv("DB_SERVICE"),
        )
        return oracledb.connect(
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            dsn=dsn,
        )
    except oracledb.Error as e:
        print(f"Erreur de connexion à Oracle : {e}")
        return None
    except (TypeError, ValueError):
        print("Fichier .env incomplet ou invalide. Vérifie DB_PORT et DB_SERVICE.")
        return None