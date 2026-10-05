import json
import os
import time

ARQUIVO_HISTORICO = "run_history.json"


def carregar_historico():
    """Carrega o histórico global de partidas e recordes."""
    if not os.path.exists(ARQUIVO_HISTORICO):
        return {
            "runs": [],
            "stats": {
                "runs_totais": 0,
                "vitorias": 0,
                "andar_maximo": 0,
                "maior_dano": 0,
                "reliquias_descobertas": []
            }
        }
    try:
        with open(ARQUIVO_HISTORICO, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {
            "runs": [],
            "stats": {
                "runs_totais": 0,
                "vitorias": 0,
                "andar_maximo": 0,
                "maior_dano": 0,
                "reliquias_descobertas": []
            }
        }


def registrar_fim_de_run(vitoria, andar_alcancado, protagonista, dano_causado=0, dano_recebido=0):
    """Registra uma run concluída ou derrota no arquivo de histórico permanente."""
    dados = carregar_historico()

    deck_nomes = [getattr(c, "nome", str(c)) for c in getattr(protagonista, "baralho", [])]
    relics_nomes = [getattr(r, "nome", str(r)) for r in getattr(protagonista, "reliquias", [])]

    nova_run = {
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "vitoria": bool(vitoria),
        "andar": int(andar_alcancado),
        "hp_final": int(getattr(protagonista, "vida", 0)),
        "sanidade_final": int(getattr(protagonista, "sanidade", 100)),
        "ouro_final": int(getattr(protagonista, "ouro", 0)),
        "tamanho_deck": len(deck_nomes),
        "cartas": deck_nomes,
        "reliquias": relics_nomes,
        "dano_causado": int(dano_causado),
        "dano_recebido": int(dano_recebido)
    }

    dados["runs"].append(nova_run)

    # Atualiza estatísticas cumulativas
    stats = dados["stats"]
    stats["runs_totais"] += 1
    if vitoria:
        stats["vitorias"] += 1
    stats["andar_maximo"] = max(stats["andar_maximo"], andar_alcancado)
    stats["maior_dano"] = max(stats["maior_dano"], dano_causado)

    reliquias_conhecidas = set(stats.get("reliquias_descobertas", []))
    for r in relics_nomes:
        reliquias_conhecidas.add(r)
    stats["reliquias_descobertas"] = list(reliquias_conhecidas)

    # Mantém as últimas 50 runs
    if len(dados["runs"]) > 50:
        dados["runs"] = dados["runs"][-50:]

    try:
        with open(ARQUIVO_HISTORICO, "w", encoding="utf-8") as f:
            json.dump(dados, f, indent=2, ensure_ascii=False)
    except Exception:
        pass

    return nova_run
