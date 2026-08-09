from flask import Flask
from flask_cors import CORS

from app.routes import api


def create_app():
    """Factory Flask : crée et configure l'application.
    Utiliser une factory (plutôt qu'une instance globale) évite les
    problèmes d'import circulaire et facilite les tests.
    """
    app = Flask(__name__)

    # Autorise le frontend (servi sur un autre port par nginx) à appeler l'API
    CORS(app)

    app.register_blueprint(api, url_prefix="/api")

    return app
