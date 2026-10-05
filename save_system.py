import os
import json
import random
import time
from classes.carta import Carta

# Constantes do Sistema de Save
ARQUIVO_SAVE_PADRAO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "save_game.json")
MINIMO_CARTAS_JOGAVEL = 10


def criar_carta_basica(tipo="golpe"):
    """Cria uma carta básica (Golpe Básico ou Defesa Básica)."""
    if tipo == "golpe":
        return Carta(
            "Golpe Básico",
            1,
            dano=6,
            descricao="Causa 6 de Dano.",
            raridade="Comum",
            tags=["BURST"]
        )
    else:
        return Carta(
            "Defesa Básica",
            1,
            bloqueio=5,
            descricao="Ganha 5 de Bloqueio.",
            raridade="Comum",
            tags=["BLOCK"]
        )


def serializar_carta(carta):
    """Converte um objeto Carta em um dicionário serializável em JSON."""
    if hasattr(carta, "to_dict"):
        return carta.to_dict()
    return {
        "nome": getattr(carta, "nome", "Golpe Básico"),
        "custo_energia": getattr(carta, "custo_energia", 1),
        "dano": getattr(carta, "dano", 0),
        "bloqueio": getattr(carta, "bloqueio", 0),
        "custo_hp": getattr(carta, "custo_hp", 0),
        "sanidade_mod": getattr(carta, "sanidade_mod", 0),
        "ritual": getattr(carta, "ritual", False),
        "descricao": getattr(carta, "descricao", ""),
        "raridade": getattr(carta, "raridade", "Comum"),
        "efeito_especial": getattr(carta, "efeito_especial", None),
        "exaustao": getattr(carta, "exaustao", False),
        "retida": getattr(carta, "retida", False),
        "ethereal": getattr(carta, "ethereal", False),
        "draw": getattr(carta, "draw", 0),
        "discard": getattr(carta, "discard", 0),
        "hits": getattr(carta, "hits", 1),
        "vulneravel": getattr(carta, "vulneravel", 0),
        "fraco": getattr(carta, "fraco", 0),
        "forca": getattr(carta, "forca", 0),
        "energia_extra": getattr(carta, "energia_extra", 0),
        "tags": list(getattr(carta, "tags", [])),
        "aprimorada": getattr(carta, "aprimorada", False),
    }


def deserializar_carta(dados):
    """Reconstrói um objeto Carta a partir de um dicionário serializado."""
    if hasattr(Carta, "from_dict"):
        return Carta.from_dict(dados)
    c = Carta(
        nome=dados.get("nome", "Golpe Básico"),
        custo_energia=dados.get("custo_energia", 1),
        dano=dados.get("dano", 0),
        bloqueio=dados.get("bloqueio", 0),
        custo_hp=dados.get("custo_hp", 0),
        sanidade_mod=dados.get("sanidade_mod", 0),
        ritual=dados.get("ritual", False),
        descricao=dados.get("descricao", ""),
        raridade=dados.get("raridade", "Comum"),
        efeito_especial=dados.get("efeito_especial", None),
        exaustao=dados.get("exaustao", False),
        retida=dados.get("retida", False),
        ethereal=dados.get("ethereal", False),
        draw=dados.get("draw", 0),
        discard=dados.get("discard", 0),
        hits=dados.get("hits", 1),
        vulneravel=dados.get("vulneravel", 0),
        fraco=dados.get("fraco", 0),
        forca=dados.get("forca", 0),
        energia_extra=dados.get("energia_extra", 0),
        tags=dados.get("tags", []),
    )
    c.aprimorada = dados.get("aprimorada", False)
    return c


def obter_todas_as_cartas_do_protagonista(protagonista):
    """
    Coleta todas as cartas do protagonista em todas as pilhas (baralho, mão, descarte, exílio),
    filtrando cartas de status transitórias de combate como Queimadura ou Ferimento.
    """
    todas = []
    todas.extend(getattr(protagonista, "baralho", []))
    todas.extend(getattr(protagonista, "mao", []))
    todas.extend(getattr(protagonista, "descarte", []))
    todas.extend(getattr(protagonista, "exilio", []))

    permanentes = []
    for c in todas:
        if c is None:
            continue
        nome = getattr(c, "nome", "")
        tags = getattr(c, "tags", [])
        if nome in ["Queimadura", "Ferimento"] or "STATUS" in tags:
            continue
        permanentes.append(c.clone())

    return permanentes


def processar_consumo_baralho(cartas, seed=None):
    """
    Regra central de término de run:
    1. Metade do baralho é consumido (perdido/sacrificado ao Vazio).
    2. O que sobrar continua com o player.
    3. Se faltarem cartas para o mínimo jogável (10), são adicionadas básicas (Golpe/Defesa) para completar.
    """
    rng = random.Random(seed) if seed is not None else random

    total = len(cartas)
    if total == 0:
        sobrantes = []
        basicas_adicionadas = []
        for i in range(MINIMO_CARTAS_JOGAVEL):
            b = criar_carta_basica("golpe" if i % 2 == 0 else "defesa")
            sobrantes.append(b)
            basicas_adicionadas.append(b)
        return {
            "cartas_originais": [],
            "consumidas": [],
            "sobrantes": sobrantes,
            "basicas_adicionadas": basicas_adicionadas,
            "baralho_final": sobrantes
        }

    # Metade do baralho é consumido (divisão inteira)
    qtd_consumir = total // 2

    # Sorteia quais cartas serão consumidas
    indices = list(range(total))
    rng.shuffle(indices)

    indices_consumidos = set(indices[:qtd_consumir])
    indices_sobrantes = [i for i in range(total) if i not in indices_consumidos]

    consumidas = [cartas[i] for i in sorted(indices_consumidos)]
    sobrantes = [cartas[i] for i in indices_sobrantes]

    # Se faltarem cartas para o mínimo jogável, adiciona cartas básicas intercaladas
    basicas_adicionadas = []
    if len(sobrantes) < MINIMO_CARTAS_JOGAVEL:
        faltam = MINIMO_CARTAS_JOGAVEL - len(sobrantes)
        for i in range(faltam):
            b = criar_carta_basica("golpe" if i % 2 == 0 else "defesa")
            sobrantes.append(b)
            basicas_adicionadas.append(b)

    return {
        "cartas_originais": list(cartas),
        "consumidas": consumidas,
        "sobrantes": sobrantes,
        "basicas_adicionadas": basicas_adicionadas,
        "baralho_final": sobrantes
    }


def carregar_dados_save(caminho=ARQUIVO_SAVE_PADRAO):
    """Lê o arquivo de save do PC se existir."""
    if not os.path.exists(caminho):
        return None
    try:
        with open(caminho, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print(f"⚠️ Erro ao ler arquivo de save '{caminho}': {e}")
        return None


def salvar_dados_save(dados, caminho=ARQUIVO_SAVE_PADRAO):
    """Grava os dados de save no disco do PC de forma persistente."""
    try:
        pasta = os.path.dirname(caminho)
        if pasta and not os.path.exists(pasta):
            os.makedirs(pasta, exist_ok=True)
        with open(caminho, "w", encoding="utf-8") as f:
            json.dump(dados, f, indent=2, ensure_ascii=False)
        return True
    except Exception as e:
        print(f"⚠️ Erro ao salvar arquivo '{caminho}': {e}")
        return False


def tem_save(caminho=ARQUIVO_SAVE_PADRAO):
    """Verifica se há um save válido no disco com cartas persistidas."""
    dados = carregar_dados_save(caminho)
    return dados is not None and "baralho" in dados and len(dados["baralho"]) > 0


def carregar_baralho_salvo(caminho=ARQUIVO_SAVE_PADRAO):
    """
    Carrega o baralho persistido no PC.
    Retorna uma lista de objetos Carta, ou None se nenhum save existir.
    """
    dados = carregar_dados_save(caminho)
    if not dados or "baralho" not in dados:
        return None

    cartas = []
    for cd in dados["baralho"]:
        try:
            cartas.append(deserializar_carta(cd))
        except Exception as e:
            print(f"⚠️ Erro ao deserializar carta: {e}")

    if len(cartas) == 0:
        return None
    return cartas


def processar_e_salvar_fim_de_run(protagonista, vitoria, andar=0, dano_causado=0, dano_recebido=0, caminho=ARQUIVO_SAVE_PADRAO, seed=None):
    """
    Executa a regra pós-run:
    - Metade do baralho é consumido.
    - O que sobrar continua com o jogador.
    - Se faltar para o mínimo jogável (10), cartas básicas completam o baralho.
    - O resultado é salvo no arquivo persistente no PC.
    """
    cartas_atuais = obter_todas_as_cartas_do_protagonista(protagonista)
    resultado = processar_consumo_baralho(cartas_atuais, seed=seed)

    baralho_final = resultado["baralho_final"]

    # Atualiza o baralho do protagonista imediatamente
    protagonista.baralho = [c.clone() for c in baralho_final]
    if hasattr(protagonista, "mao"):
        protagonista.mao.clear()
    if hasattr(protagonista, "descarte"):
        protagonista.descarte.clear()
    if hasattr(protagonista, "exilio"):
        protagonista.exilio.clear()

    # Prepara o registro do save
    dados_existentes = carregar_dados_save(caminho) or {}
    runs_totais = dados_existentes.get("runs_concluidas", 0) + 1

    dados_salvar = {
        "versao": 1,
        "ultima_atualizacao": time.strftime("%Y-%m-%d %H:%M:%S"),
        "runs_concluidas": runs_totais,
        "baralho": [serializar_carta(c) for c in baralho_final],
        "ultimo_fim_run": {
            "vitoria": bool(vitoria),
            "andar": int(andar),
            "cartas_iniciais_qtd": len(cartas_atuais),
            "consumidas_qtd": len(resultado["consumidas"]),
            "consumidas_nomes": [c.nome for c in resultado["consumidas"]],
            "sobrantes_qtd": len(resultado["sobrantes"]) - len(resultado["basicas_adicionadas"]),
            "sobrantes_nomes": [c.nome for c in resultado["sobrantes"][:len(resultado["sobrantes"]) - len(resultado["basicas_adicionadas"])]],
            "basicas_adicionadas_qtd": len(resultado["basicas_adicionadas"]),
            "basicas_adicionadas_nomes": [c.nome for c in resultado["basicas_adicionadas"]],
            "tamanho_final": len(baralho_final),
            "dano_causado": int(dano_causado),
            "dano_recebido": int(dano_recebido)
        }
    }

    salvar_dados_save(dados_salvar, caminho)

    return {
        "consumidas": resultado["consumidas"],
        "sobrantes": resultado["sobrantes"][:len(resultado["sobrantes"]) - len(resultado["basicas_adicionadas"])],
        "basicas_adicionadas": resultado["basicas_adicionadas"],
        "baralho_final": baralho_final,
        "caminho_save": caminho
    }


def deletar_save(caminho=ARQUIVO_SAVE_PADRAO):
    """Apaga o arquivo de save (para reset ou isolamento de testes)."""
    if os.path.exists(caminho):
        try:
            os.remove(caminho)
            return True
        except Exception:
            return False
    return False
