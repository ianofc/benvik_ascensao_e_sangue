from flask_sqlalchemy import SQLAlchemy
from flask import Flask
from config import DevelopmentConfig # Importa as configurações do Flask

db = SQLAlchemy()

def create_app(config_class=DevelopmentConfig):
    """Cria e configura a aplicação Flask."""
    app = Flask(__name__)
    app.config.from_object(config_class)
    db.init_app(app)

    # Importa as rotas (serão implementadas no arquivo api/game_routes.py)
    # from .api import register_blueprints
    # register_blueprints(app)

    # Cria as tabelas do DB se não existirem
    with app.app_context():
        db.create_all()
        # O MotorDoJogo deve ser inicializado aqui após o DB

    return app

# A execução principal será em run.py