from ..database import db
from .character import Personagem, Trait, EstiloDeVida
from .faction import Faccao
from .game_state import GameState

# Este arquivo agrupa todas as importações para facilitar o uso no Motor do Jogo
# e na aplicação.# Importações de modelos para acesso simplificado
from backend.database import db
from .character import Personagem, Trait, EstiloDeVida
from .faction import Faccao
from .game_state import GameState, Issue, Regiao

# Este arquivo torna as classes de modelo acessíveis diretamente através de `from backend import models`
# (Embora as rotas da API usem a importação absoluta direta para ser mais explícito).