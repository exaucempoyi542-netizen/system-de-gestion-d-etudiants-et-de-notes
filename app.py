"""
app.py — Point d'entrée de l'application Flask.

Lance le serveur de développement sur http://127.0.0.1:5000
"""

import sys
import os

# Ajouter le répertoire racine au path pour les imports
sys.path.insert(0, os.path.dirname(__file__))

from flask import Flask, render_template
from api.routes import api_bp


def create_app() -> Flask:
    """Factory : crée et configure l'application Flask."""
    app = Flask(__name__)
    app.register_blueprint(api_bp)

    @app.route("/")
    def index():
        return render_template("index.html")

    @app.route("/web/etudiants")
    def etudiants_page():
        return render_template("etudiants.html")

    @app.route("/web/cours")
    def cours_page():
        return render_template("cours.html")

    @app.route("/web/notes")
    def notes_page():
        return render_template("notes.html")

    @app.route("/web/bulletin")
    def bulletin_page():
        return render_template("bulletin.html")

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True, port=5000)
