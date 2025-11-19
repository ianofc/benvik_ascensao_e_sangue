# Correção: Usamos importações absolutas relativas ao pacote 'backend'
# Nota: Para este código funcionar, certifique-se de ter um arquivo 'config.py' e 'database.py' 
# no diretório 'backend/', e um arquivo '__init__.py' vazio lá também para definir 'backend' como um pacote.
from backend.database import create_app, db 
from backend.config import DevelopmentConfig
from backend.models import GameState

# 1. Cria a instância do Flask (sem o contexto do app ainda)
app = create_app(config_class=DevelopmentConfig) # Passa a config diretamente

# 2. Importa e registra os Blueprints (Rotas)
from backend.api.game_routes import game_bp
app.register_blueprint(game_bp)

# 3. Inicializa o MotorDoJogo após o app estar criado
from backend.game_engine.simulation_core import SimulationCore
game_core = SimulationCore(app) # Passa a referência da aplicação

if __name__ == '__main__':
    # Cria as tabelas e roda a inicialização do estado do jogo (se necessário)
    with app.app_context():
        db.create_all()
        
        # Se for a primeira execução, inicializa o estado
        # Acesso direto ao GameState do modelo importado
        if not GameState.query.first(): 
             # Nota: O método initialize_game é chamado via API /initialize. 
             # Deixamos a inicialização aqui para que o DB tenha dados básicos se necessário.
             print("Aviso: Estado do jogo inicializado automaticamente (melhor fazer via API /initialize).")
             game_core.initialize_game()
            
    # Inicia o servidor Flask
    print("Iniciando o servidor Flask em http://127.0.0.1:5000/")
    print("Use a rota /api/game/initialize (POST) para começar ou /api/game/state (GET) para ver o estado.")
    app.run(debug=True, host='0.0.0.0')