from flask import Flask


def create_app():
    """Crée l'application Flask et enregistre le contrôleur (Blueprint "main")."""
    app = Flask(__name__)

    # Le Blueprint est défini dans app/controllers/routes.py sous le nom "main"
    from app.controllers.routes import main
    app.register_blueprint(main)

    return app
