from ..database import db

# Tabela de Facções (Partidos Políticos)
class Faccao(db.Model):
    __tablename__ = 'faccoes'
    id = db.Column(db.Integer, primary_key=True)
    codigo = db.Column(db.String(10), unique=True, nullable=False) # Ex: NDP, PWB
    nome = db.Column(db.String(100), nullable=False)
    ideologia = db.Column(db.String(100))
    lealdade = db.Column(db.Integer, default=50) # 0 a 100
    poder_militar = db.Column(db.Float, default=1.0) # Modificador no caso de Golpe
    
    # Relação com o líder (opcional, pode ser um Personagem)
    lider_id = db.Column(db.Integer, db.ForeignKey('personagens.id'))
    lider = db.relationship('Personagem', backref='faccao_lider', uselist=False)

    def __repr__(self):
        return f"<Facção {self.codigo} - Lealdade: {self.lealdade}%>"