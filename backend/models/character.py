from ..database import db

# Tabela de Personagem (Imperador, Herdeiros, Conselheiros)
class Personagem(db.Model):
    __tablename__ = 'personagens'
    id = db.Column(db.Integer, primary_key=True)
    
    # Dados de Personagem
    nome = db.Column(db.String(100), nullable=False)
    dinastia = db.Column(db.String(100), nullable=False)
    idade = db.Column(db.Integer, default=45)
    
    # Atributos (Números)
    marcial = db.Column(db.Integer, default=10)
    intriga = db.Column(db.Integer, default=10)
    administracao = db.Column(db.Integer, default=10)
    diplomacia = db.Column(db.Integer, default=10)
    erudicao = db.Column(db.Integer, default=10)
    piedade = db.Column(db.Integer, default=10)
    
    # Status Dinástico/Político
    # Lealdade à Dinastia (importante para evitar golpes/facções)
    lealdade_dinastia = db.Column(db.Integer, default=80) 
    # Estresse (CK3-style)
    estresse = db.Column(db.Integer, default=0)
    
    # Relacionamento com Traços (Many-to-Many - Simplificado para texto)
    traços_list = db.Column(db.String(255), default="") 
    estilo_vida = db.Column(db.String(50), default="Administração")

    def __repr__(self):
        return f"<Personagem {self.nome} - Adm:{self.administracao}, Intriga:{self.intriga}>"

class Trait(db.Model):
    __tablename__ = 'traits'
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(50), unique=True, nullable=False)
    # Modificadores de Atributos/Efeitos
    efeitos_json = db.Column(db.Text) 
    
    def __repr__(self):
        return f"<Trait {self.nome}>"

class EstiloDeVida(db.Model):
    __tablename__ = 'estilos_vida'
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(50), unique=True, nullable=False)
    atributo_principal = db.Column(db.String(20), nullable=False) # Ex: "Administração"
    
    def __repr__(self):
        return f"<EstiloDeVida {self.nome}>"