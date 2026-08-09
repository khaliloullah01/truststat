import os
import psycopg2
from psycopg2.extras import RealDictCursor


def get_connection():
    """Ouvre une nouvelle connexion à PostgreSQL à partir de DATABASE_URL.

    DATABASE_URL est injectée par docker-compose.yml (variable d'environnement
    du service backend) et pointe vers le service 'db' du réseau Docker interne
    — jamais vers 'localhost' ou une IP en dur.
    """
    database_url = os.environ["DATABASE_URL"]
    return psycopg2.connect(database_url, cursor_factory=RealDictCursor)
