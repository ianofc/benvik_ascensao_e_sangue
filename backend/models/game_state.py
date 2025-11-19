from ..database import db

# Tabela para armazenar o estado global do jogo (apenas uma linha)
class GameState(db.Model):
    __tablename__ = 'game_state'
    id = db.Column(db.Integer, primary_key=True)
    
    # Variáveis de Jogo
    turno = db.Column(db.Integer, default=1) # O "Ano" do jogo
    tesouro_benbeniens = db.Column(db.Float, default=0.0)
    renome_dinastico = db.Column(db.Integer, default=0)
    
    # Status da Nação [cite: FireShot Capture 009 - NationStates - The Empire of Benvik - [www.nationstates.net].pdf]
    civil_rights = db.Column(db.Float, default=0.5) 
    political_freedom = db.Column(db.Float, default=0.5)
    economy_status = db.Column(db.Float, default=0.7) 
    law_order = db.Column(db.Float, default=0.8)

    # Issue em andamento
    current_issue_id = db.Column(db.Integer, db.ForeignKey('issues.id'))
    current_issue = db.relationship('Issue', backref='game_state', uselist=False)

    # ID do Imperador atual (FK para Personagem)
    current_emperor_id = db.Column(db.Integer, db.ForeignKey('personagens.id'))
    current_emperor = db.relationship('Personagem', backref='reign', uselist=False, foreign_keys=[current_emperor_id])

    def __repr__(self):
        return f"<GameState Turno:{self.turno} - Tesouro:{self.tesouro_benbeniens:,.2f}>"

# Tabela para Questões de Estado (Issues)
class Issue(db.Model):
    __tablename__ = 'issues'
    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(255), nullable=False)
    descricao = db.Column(db.Text)
    
    # Opções e seus impactos (armazenados como JSON string para flexibilidade)
    opcoes_json = db.Column(db.Text) # Ex: [{"texto": "Opcao 1", "impacto": {"RU": 10, "Economia": 0.1}}, ...]
    
    def __repr__(self):
        return f"<Issue {self.titulo}>"

# Tabela para Regiões (Mapa)
class Regiao(db.Model):
    __tablename__ = 'regioes'
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False) # Ex: Benvitown, Amil
    populacao = db.Column(db.Float, default=0.0)
    
    # Indústrias Locais e seus valores de produção base
    industrias_json = db.Column(db.Text) # Ex: {"Turismo": 400000, "Finanças": 250000}

    def __repr__(self):
        return f"<Região {self.nome}>"