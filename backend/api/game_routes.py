from flask import Blueprint, jsonify, request
# Importações corrigidas: Usando o nome do pacote raiz (backend) para importações robustas
from backend.database import db
from backend.models import GameState, Personagem, Faccao, Issue
from backend.game_engine.simulation_core import SimulationCore, get_static_data

# Cria um Blueprint para as rotas do jogo
game_bp = Blueprint('game_api', __name__, url_prefix='/api/game')

# Instancia o motor do jogo (o app será injetado no run.py)
game_core = None

@game_bp.route('/initialize', methods=['POST'])
def initialize_game():
    """Rota para iniciar ou resetar o estado do jogo."""
    global game_core
    if not game_core:
        # Usa a instância da aplicação Flask já criada (ver run.py)
        app = db.get_app() 
        game_core = SimulationCore(app)
        
    try:
        game_state = game_core.initialize_game()
        return jsonify({"message": f"Jogo inicializado com sucesso. Imperador: {game_state.current_emperor.nome}"}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

@game_bp.route('/state', methods=['GET'])
def get_game_state():
    """Retorna o estado atual do jogo, Imperador e Facções."""
    game_state = GameState.query.first()
    if not game_state:
        return jsonify({"message": "Jogo não inicializado."}), 404
    
    imperador = game_state.current_emperor
    faccoes = Faccao.query.all()
    current_issue = game_state.current_issue

    # Serialização simples para JSON
    # Nota: Assumindo que o Imperador tem um campo 'atributos' para serializar
    imperador_atributos = {}
    if hasattr(imperador, 'marcial'): # Verifica se os campos existem antes de tentar acessá-los
        imperador_atributos = {
            "marcial": imperador.marcial,
            "intriga": imperador.intriga,
            "administracao": imperador.administracao,
            "diplomacia": imperador.diplomacia,
            "erudicao": imperador.erudicao,
            "piedade": imperador.piedade,
        }

    # Simplificamos o tratamento da Issue aqui (já que não temos o código completo do Personagem)
    try:
        opcoes_issue = json.loads(current_issue.opcoes_json) if current_issue and current_issue.opcoes_json else []
    except Exception:
        opcoes_issue = [{"texto": "Erro ao carregar opções.", "impacto": {}}]


    state_data = {
        "turno": game_state.turno,
        "tesouro_benbeniens": f"{game_state.tesouro_benbeniens:,.2f}",
        "renome_dinastico": game_state.renome_dinastico,
        "status_nacao": {
            "civil_rights": f"{game_state.civil_rights:.2f}",
            "political_freedom": f"{game_state.political_freedom:.2f}",
            "economy_status": f"{game_state.economy_status:.2f}",
            "law_order": f"{game_state.law_order:.2f}",
        },
        "imperador": {
            "nome": imperador.nome,
            "dinastia": imperador.dinastia,
            "idade": imperador.idade,
            "atributos": imperador_atributos, # Usamos o dicionário criado
            "estresse": imperador.estresse
        },
        "faccoes": [{
            "codigo": f.codigo,
            "nome": f.nome,
            "lealdade": f.lealdade
        } for f in faccoes],
        "current_issue": {
            "id": current_issue.id,
            "titulo": current_issue.titulo,
            "descricao": current_issue.descricao,
            "opcoes": opcoes_issue
        } if current_issue else None
    }
    return jsonify(state_data)

@game_bp.route('/turn', methods=['POST'])
def advance_turn():
    """Avança o turno do jogo com a decisão do usuário (issue)."""
    global game_core
    if not game_core:
        return jsonify({"message": "Motor do jogo não inicializado. Chame /initialize primeiro."}), 400
    
    data = request.get_json()
    chosen_option_index = data.get('option_index', 0)

    try:
        # Processa o turno no core
        resultado = game_core.process_turn(chosen_option_index)
        
        # Se for uma string, é um evento crítico (morte/golpe)
        if isinstance(resultado, str) and ("SUCESSÃO" in resultado or "GOLPE" in resultado):
            return jsonify({"message": resultado, "critical_event": True}), 200
        
        return jsonify({"message": resultado, "critical_event": False}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": f"Erro ao processar turno: {str(e)}"}), 500