import os
import sqlite3
import time

from logger import registrar_erro, registrar_info

ARQUIVO_BANCO_PADRAO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ranking.db")
DIFICULDADES_VALIDAS = ("Fácil", "Médio", "Difícil")

_MAPA_DIFICULDADES = {
    "facil": "Fácil",
    "fácil": "Fácil",
    "medio": "Médio",
    "médio": "Médio",
    "dificil": "Difícil",
    "difícil": "Difícil",
}


class RankingDatabase:
    """Gerencia a persistência de pontuações e ranking utilizando SQLite."""

    def __init__(self, db_path=None):
        self.db_path = db_path or ARQUIVO_BANCO_PADRAO
        self._inicializar_tabela()

    def _conectar(self):
        pasta = os.path.dirname(self.db_path)
        if pasta and not os.path.exists(pasta):
            os.makedirs(pasta, exist_ok=True)
        return sqlite3.connect(self.db_path, timeout=5.0)

    def _inicializar_tabela(self):
        try:
            with self._conectar() as conn:
                conn.execute(
                    """
                    CREATE TABLE IF NOT EXISTS ranking (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        nome_jogador TEXT NOT NULL,
                        pontuacao INTEGER NOT NULL,
                        dificuldade TEXT NOT NULL,
                        andar_alcancado INTEGER NOT NULL,
                        vitoria INTEGER NOT NULL DEFAULT 0,
                        tempo_segundos REAL NOT NULL DEFAULT 0.0,
                        data_hora TEXT NOT NULL
                    )
                    """
                )
                conn.commit()
        except sqlite3.Error as e:
            registrar_erro("database", f"Erro ao inicializar tabela de ranking: {e}", exc_info=True)
        except Exception as e:
            registrar_erro("database", f"Falha inesperada ao abrir banco '{self.db_path}': {e}", exc_info=True)

    @staticmethod
    def normalizar_dificuldade(dificuldade):
        if not isinstance(dificuldade, str):
            return None
        return _MAPA_DIFICULDADES.get(dificuldade.strip().lower())

    def registrar_pontuacao(
        self,
        nome_jogador,
        pontuacao,
        dificuldade,
        andar_alcancado=0,
        vitoria=False,
        tempo_segundos=0.0,
        data_hora=None,
    ):
        """Valida e insere uma nova pontuação no banco SQLite."""
        if not isinstance(nome_jogador, str):
            registrar_erro("database", f"Tentativa inválida de acesso ao banco: nome_jogador não é texto ({type(nome_jogador).__name__}).")
            return False

        nome_limpo = nome_jogador.strip()
        if not nome_limpo or "\x00" in nome_limpo or len(nome_limpo) > 30:
            registrar_erro("database", f"Tentativa inválida de registro no ranking: nome_jogador='{nome_jogador}'.")
            return False

        dif_norm = self.normalizar_dificuldade(dificuldade)
        if dif_norm not in DIFICULDADES_VALIDAS:
            registrar_erro("database", f"Tentativa inválida de registro no ranking: dificuldade desconhecida '{dificuldade}'.")
            return False

        try:
            pts = int(pontuacao)
            andar = int(andar_alcancado)
            tempo = float(tempo_segundos)
        except (TypeError, ValueError):
            registrar_erro("database", f"Tentativa inválida de registro no ranking: tipos numéricos inválidos (pts={pontuacao}, andar={andar_alcancado}).")
            return False

        if pts < 0 or andar < 0 or andar > 15 or tempo < 0:
            registrar_erro("database", f"Tentativa inválida de registro no ranking: valores fora do intervalo (pts={pts}, andar={andar}, tempo={tempo}).")
            return False

        timestamp = data_hora or time.strftime("%Y-%m-%d %H:%M:%S")

        try:
            with self._conectar() as conn:
                conn.execute(
                    """
                    INSERT INTO ranking (
                        nome_jogador, pontuacao, dificuldade, andar_alcancado, vitoria, tempo_segundos, data_hora
                    ) VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (nome_limpo, pts, dif_norm, andar, 1 if vitoria else 0, round(tempo, 2), timestamp)
                )
                conn.commit()
            registrar_info("database", f"Pontuação registrada: jogador='{nome_limpo}', pts={pts}, dif='{dif_norm}', andar={andar}.")
            return True
        except sqlite3.Error as e:
            registrar_erro("database", f"Erro SQLite ao inserir registro no ranking: {e}", exc_info=True)
            return False

    def obter_ranking(self, limite=10, dificuldade=None):
        """Retorna os melhores registros ordenados por pontuação decrescente."""
        try:
            lim = int(limite)
            if lim <= 0 or lim > 500:
                registrar_erro("database", f"Tentativa inválida de consulta ao ranking: limite={limite}.")
                return []
        except (TypeError, ValueError):
            registrar_erro("database", f"Tentativa inválida de consulta ao ranking: limite não numérico '{limite}'.")
            return []

        dif_filtro = None
        if dificuldade is not None and str(dificuldade).strip().lower() not in ("", "todas", "all"):
            dif_filtro = self.normalizar_dificuldade(dificuldade)
            if dif_filtro is None:
                registrar_erro("database", f"Tentativa inválida de filtro no ranking: dificuldade '{dificuldade}'.")
                return []

        try:
            with self._conectar() as conn:
                conn.row_factory = sqlite3.Row
                if dif_filtro:
                    rows = conn.execute(
                        """
                        SELECT id, nome_jogador, pontuacao, dificuldade, andar_alcancado, vitoria, tempo_segundos, data_hora
                        FROM ranking
                        WHERE dificuldade = ?
                        ORDER BY pontuacao DESC, andar_alcancado DESC, tempo_segundos ASC, id ASC
                        LIMIT ?
                        """,
                        (dif_filtro, lim)
                    ).fetchall()
                else:
                    rows = conn.execute(
                        """
                        SELECT id, nome_jogador, pontuacao, dificuldade, andar_alcancado, vitoria, tempo_segundos, data_hora
                        FROM ranking
                        ORDER BY pontuacao DESC, andar_alcancado DESC, tempo_segundos ASC, id ASC
                        LIMIT ?
                        """,
                        (lim,)
                    ).fetchall()
                return [dict(row) for row in rows]
        except sqlite3.Error as e:
            registrar_erro("database", f"Erro SQLite ao consultar ranking: {e}", exc_info=True)
            return []

    def obter_posicao(self, pontuacao):
        try:
            pts = int(pontuacao)
            with self._conectar() as conn:
                row = conn.execute(
                    "SELECT COUNT(*) FROM ranking WHERE pontuacao > ?",
                    (pts,)
                ).fetchone()
                return int(row[0]) + 1 if row else 1
        except sqlite3.Error as e:
            registrar_erro("database", f"Erro SQLite ao calcular posição: {e}", exc_info=True)
            return 1

    def contar_registros(self):
        try:
            with self._conectar() as conn:
                row = conn.execute("SELECT COUNT(*) FROM ranking").fetchone()
                return int(row[0]) if row else 0
        except sqlite3.Error as e:
            registrar_erro("database", f"Erro SQLite ao contar registros: {e}", exc_info=True)
            return 0
