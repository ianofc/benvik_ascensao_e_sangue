import random
import json
from ..models import db, Personagem, Faccao, GameState, Issue, Regiao
from ..database import create_app
from ..config import DevelopmentConfig

# Definições de dados estáticos para inicialização
STATIC_DATA = {
    "faccoes": {
        "NDP": {"nome": "National Democratic Party", "ideologia": "Centro/Governo", "apoio_base": 55},
        "PWB": {"nome": "Benvikian Workers Party", "ideologia": "Trabalhista/Social", "apoio_base": 22},
        "CCAT": {"nome": "Conservative Christian Alliance", "ideologia": "Religiosa/Conservadora", "apoio_base": 15},
        "RU": {"nome": "Republican Union", "ideologia": "Capitalista/Livre Mercado", "apoio_base": 8},
        "NAENPA": {"nome": "National Environmental Party", "ideologia": "Ambientalista", "apoio_base": 5}
    },
    "regioes": {
        "Benvitown": {"populacao": 5.78e9, "industrias": {"Tourism": 400000, "Finance": 250000, "Arms Manufacturing": 150000}},
        "Amil": {"populacao": 1.5e9, "industrias": {"Tourism": 200000, "Transport": 100000}},
        "Lake Benviken Region": {"populacao": 2.0e8, "industrias": {"Tourism": 100000, "Beef-Based Agriculture": 120000}},
    },
    "issues": [
        {
            "titulo": "Escassez de Água em Benvitown!",
            "descricao": "Nossas principais cidades sofrem com racionamento. Precisamos de uma solução urgente.",
            "opcoes": [
                {"texto": "Opção A: Grande Investimento em Infraestrutura", "impacto": {"RU": -15, "PWB": 10, "NAENPA": 5, "Tesouro": -500e9, "Law&Order": -0.05}},
                {"texto": "Opção B: Privatizar o Abastecimento (Corte de Custos)", "impacto": {"RU": 15, "PWB": -20, "Tesouro": 200e9, "Economy": 0.05}},
            ]
        },
        # Outras Issues podem ser adicionadas aqui
    ]
}

class SimulationCore:
    """Motor central do jogo para processar a simulação por turnos."""
    def __init__(self, app):
        self.app = app
        self.db = db # Instância do SQLAlchemy

    def initialize_game(self, imperador_nome="Nai Sotnas I", dinastia_nome="Sotnas"):
        """Inicializa o estado do jogo e os dados no DB."""
        with self.app.app_context():
            # 1. Cria o Imperador (se não existir)
            imperador = Personagem.query.filter_by(nome=imperador_nome).first()
            if not imperador:
                imperador = Personagem(
                    nome=imperador_nome,
                    dinastia=dinastia_nome,
                    administracao=20, intriga=18, marcial=15, diplomacia=12, erudicao=10, piedade=13,
                    traços_list="Disciplinado, Autoritário"
                )
                self.db.session.add(imperador)

            # 2. Cria Facções (se não existirem)
            for codigo, dados in STATIC_DATA["faccoes"].items():
                if not Faccao.query.filter_by(codigo=codigo).first():
                    self.db.session.add(Faccao(codigo=codigo, nome=dados["nome"], 
                                             ideologia=dados["ideologia"], apoio_base=dados["apoio_base"]))

            # 3. Cria Regiões
            for nome, dados in STATIC_DATA["regioes"].items():
                if not Regiao.query.filter_by(nome=nome).first():
                    self.db.session.add(Regiao(nome=nome, populacao=dados["populacao"], 
                                              industrias_json=json.dumps(dados["industrias"])))

            # 4. Cria Issues (Questões)
            for issue_data in STATIC_DATA["issues"]:
                 if not Issue.query.filter_by(titulo=issue_data["titulo"]).first():
                    self.db.session.add(Issue(titulo=issue_data["titulo"], 
                                             descricao=issue_data["descricao"], 
                                             opcoes_json=json.dumps(issue_data["opcoes"])))

            # 5. Cria GameState
            game_state = GameState.query.first()
            if not game_state:
                game_state = GameState(
                    tesouro_benbeniens=DevelopmentConfig.INITIAL_BENBENIENS,
                    current_emperor=imperador,
                    current_issue=Issue.query.first() # Inicia com a primeira issue
                )
                self.db.session.add(game_state)
            else:
                 game_state.current_emperor = imperador
                 game_state.current_issue = Issue.query.first() 
                 
            self.db.session.commit()
            return game_state

    def process_turn(self, chosen_option_index=0):
        """Avança o jogo em um turno, aplicando os efeitos da decisão."""
        with self.app.app_context():
            game_state = GameState.query.first()
            imperador = game_state.current_emperor
            current_issue = game_state.current_issue
            
            if not game_state or not imperador or not current_issue:
                return "Erro: Estado do jogo incompleto."

            # 1. Aplica Efeitos da Decisão (Issue)
            opcoes = json.loads(current_issue.opcoes_json)
            if 0 <= chosen_option_index < len(opcoes):
                impactos = opcoes[chosen_option_index]["impacto"]
                print(f"Decisão tomada: {opcoes[chosen_option_index]['texto']}")
                
                # Aplica impacto financeiro e de status
                game_state.tesouro_benbeniens += impactos.get("Tesouro", 0)
                game_state.economy_status += impactos.get("Economy", 0)
                game_state.civil_rights += impactos.get("CivilRights", 0)
                game_state.law_order += impactos.get("Law&Order", 0)

                # Aplica impacto nas Facções
                for codigo, valor in impactos.items():
                    faccao = Faccao.query.filter_by(codigo=codigo).first()
                    if faccao and codigo in FACCOES_DADOS: # Garante que só afeta Facções
                        faccao.lealdade = max(0, min(100, faccao.lealdade + valor))
                        print(f" - Lealdade de {faccao.codigo}: {valor}")
                
                # Adiciona estresse ao Imperador por decisões difíceis (ex: Opção B é opressiva)
                if "Economy" in impactos and impactos["Economy"] > 0.04 and "PWB" in impactos and impactos["PWB"] < -15:
                    imperador.adicionar_estresse(10)
            
            # 2. Simulação de Economia (Exemplo simplificado)
            receita_total = sum(regiao.calcular_receita() for regiao in Regiao.query.all())
            custo_operacional = 300e9 # Base de custo
            
            lucro = (receita_total * DevelopmentConfig.INCOME_TAX_RATE) - custo_operacional
            game_state.tesouro_benbeniens += lucro
            
            # 3. Verificação de Condições (Golpe)
            for faccao in Faccao.query.all():
                if faccao.verificar_golpe(imperador.atributos.get("Intriga", 10)):
                    print(f"!!! GOLPE DE ESTADO! O Imperador {imperador.nome} foi deposto(a) pela facção {faccao.nome} !!!")
                    self.db.session.rollback() # Aborta a sessão se houver golpe
                    return self.iniciar_sucessao(motivo="Golpe de Estado")

            # 4. Transição de Turno
            game_state.turno += 1
            imperador.idade += 1
            
            # 5. Nova Issue e Sucessão (se necessário)
            next_issue = Issue.query.order_by(Issue.id).filter(Issue.id > current_issue.id).first()
            if not next_issue:
                 # Volta para a primeira issue se todas foram processadas
                 game_state.current_issue = Issue.query.order_by(Issue.id).first()
            else:
                 game_state.current_issue = next_issue
            
            self.db.session.commit()

            # 6. Morte e Sucessão Dinástica
            if imperador.idade >= 80 and random.random() < 0.2:
                return self.iniciar_sucessao(motivo="Morte Natural")

            return f"Turno {game_state.turno - 1} concluído. Novo Tesouro: {game_state.tesouro_benbeniens:,.2f} Benbeniens."
            
    def iniciar_sucessao(self, motivo):
        """Cria um novo Imperador (Herdeiro) e o define como governante."""
        with self.app.app_context():
            game_state = GameState.query.first()
            
            # Lógica complexa de Herança (simplificada para o blueprint)
            # Cria um novo herdeiro com atributos aleatórios baseados no estilo CK3
            herdeiro_attributes = {attr: random.randint(5, 20) for attr in Personagem.ATRIBUTOS_PADRAO}
            herdeiro = Personagem(
                nome=f"Nai Sotnas {game_state.turno}", # Nome dinástico com o turno para diferenciar
                dinastia=game_state.current_emperor.dinastia,
                idade=random.randint(18, 30),
                atributos=herdeiro_attributes,
                traços=["Impulsivo", "Inexperiente"] # Novos traços
            )
            self.db.session.add(herdeiro)
            game_state.current_emperor = herdeiro
            game_state.renome_dinastico += 100 # Ganhos por Sucessão
            
            self.db.session.commit()
            
            return f"*** NOVA SUCESSÃO (Motivo: {motivo}) ***. O novo Imperador é: {herdeiro.nome}."

# Exportar dados estáticos para o motor do jogo 
def get_static_data():
    return STATIC_DATA