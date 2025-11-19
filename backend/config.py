import os

class Config:
    """Configurações de ambiente para o Flask."""
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'uma-chave-secreta-muito-dificil'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///benvik.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Configurações do jogo
    TURN_DURATION_YEARS = 1
    INITIAL_BENBENIENS = 711.73e12
    INCOME_TAX_RATE = 0.718

class DevelopmentConfig(Config):
    DEBUG = True
    
# O ambiente de execução deve ser definido via variáveis de ambiente.