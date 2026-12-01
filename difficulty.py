class DifficultyConfig:
    """Configuração de um nível de dificuldade do jogo."""

    def __init__(
        self,
        diff_id,
        nome,
        descricao,
        velocidade_jogo,
        delay_turno_inimigo_frames,
        fator_animacao,
        inimigos_fase_1,
        inimigos_fase_2,
        mult_hp_inimigo,
        mult_dano_inimigo,
        tempo_limite_turno,
        obstaculos_iniciais,
        multiplicador_pontuacao,
    ):
        self.id = diff_id
        self.nome = nome
        self.descricao = descricao
        self.velocidade_jogo = velocidade_jogo
        self.delay_turno_inimigo_frames = delay_turno_inimigo_frames
        self.fator_animacao = fator_animacao
        self.inimigos_fase_1 = inimigos_fase_1
        self.inimigos_fase_2 = inimigos_fase_2
        self.mult_hp_inimigo = mult_hp_inimigo
        self.mult_dano_inimigo = mult_dano_inimigo
        self.tempo_limite_turno = tempo_limite_turno
        self.obstaculos_iniciais = obstaculos_iniciais
        self.multiplicador_pontuacao = multiplicador_pontuacao

    def obter_qtd_inimigos(self, andar, tipo_no="combate"):
        """Retorna a quantidade de inimigos na onda de acordo com a fase e andar."""
        if tipo_no == "boss":
            return 2 if self.id == "dificil" else 1
        if andar >= 8:
            return self.inimigos_fase_2
        if andar >= 3 and self.id == "dificil":
            return self.inimigos_fase_1
        return 1

    def to_dict(self):
        return {
            "id": self.id,
            "nome": self.nome,
            "velocidade_jogo": self.velocidade_jogo,
            "tempo_limite_turno": self.tempo_limite_turno,
            "obstaculos_iniciais": self.obstaculos_iniciais,
            "multiplicador_pontuacao": self.multiplicador_pontuacao,
        }


DIFICULDADES = {
    "facil": DifficultyConfig(
        diff_id="facil",
        nome="Fácil",
        descricao="Ritmo calmo, inimigos unitários e sem limite de tempo por turno.",
        velocidade_jogo=1.0,
        delay_turno_inimigo_frames=48,
        fator_animacao=1.0,
        inimigos_fase_1=1,
        inimigos_fase_2=1,
        mult_hp_inimigo=0.85,
        mult_dano_inimigo=0.80,
        tempo_limite_turno=None,
        obstaculos_iniciais=0,
        multiplicador_pontuacao=1.0,
    ),
    "medio": DifficultyConfig(
        diff_id="medio",
        nome="Médio",
        descricao="Velocidade padrão, ondas duplas na Fase 2 e 45s por turno.",
        velocidade_jogo=1.3,
        delay_turno_inimigo_frames=36,
        fator_animacao=1.25,
        inimigos_fase_1=1,
        inimigos_fase_2=2,
        mult_hp_inimigo=1.0,
        mult_dano_inimigo=1.0,
        tempo_limite_turno=45.0,
        obstaculos_iniciais=1,
        multiplicador_pontuacao=1.5,
    ),
    "dificil": DifficultyConfig(
        diff_id="dificil",
        nome="Difícil",
        descricao="Ritmo acelerado, ondas duplas constantes, obstáculos e 25s por turno.",
        velocidade_jogo=1.7,
        delay_turno_inimigo_frames=26,
        fator_animacao=1.55,
        inimigos_fase_1=2,
        inimigos_fase_2=2,
        mult_hp_inimigo=1.20,
        mult_dano_inimigo=1.20,
        tempo_limite_turno=25.0,
        obstaculos_iniciais=2,
        multiplicador_pontuacao=2.0,
    ),
}

_ALIASES = {
    "facil": "facil",
    "fácil": "facil",
    "easy": "facil",
    "medio": "medio",
    "médio": "medio",
    "normal": "medio",
    "medium": "medio",
    "dificil": "dificil",
    "difícil": "dificil",
    "hard": "dificil",
}


def obter_dificuldade(chave="medio"):
    if isinstance(chave, DifficultyConfig):
        return chave
    chave_norm = str(chave or "medio").strip().lower()
    diff_id = _ALIASES.get(chave_norm, "medio")
    return DIFICULDADES[diff_id]


def listar_dificuldades():
    return [DIFICULDADES["facil"], DIFICULDADES["medio"], DIFICULDADES["dificil"]]


def calcular_pontuacao(
    andar_alcancado,
    inimigos_derrotados,
    dano_causado,
    ouro,
    vida_atual,
    sanidade_atual,
    vitoria=False,
    tempo_segundos=0.0,
    dificuldade="medio",
):
    cfg = obter_dificuldade(dificuldade)

    base = 0
    base += max(0, int(andar_alcancado)) * 100
    base += max(0, int(inimigos_derrotados)) * 150
    base += max(0, int(dano_causado)) * 2
    base += max(0, int(ouro))
    base += max(0, int(vida_atual)) * 5
    base += max(0, int(sanidade_atual)) * 3

    if vitoria:
        base += 1200
        bonus_tempo = max(0, 600 - int(max(0.0, tempo_segundos)))
        base += bonus_tempo

    return max(0, int(round(base * cfg.multiplicador_pontuacao)))
