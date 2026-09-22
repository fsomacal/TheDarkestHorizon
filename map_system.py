import random
import copy


class MapNode:
    """Representa um nó no mapa procedural."""

    def __init__(self, node_id, andar, tipo, conexoes=None, feito=False, dificuldade="normal", dados=None):
        self.node_id = node_id
        self.andar = andar
        self.tipo = tipo  # "bencao", "combate", "elite", "evento", "loja", "fogueira", "boss"
        self.conexoes = conexoes if conexoes is not None else []  # Lista de node_ids de destino
        self.feito = feito
        self.dificuldade = dificuldade
        self.dados = dados if dados is not None else {}

    def to_dict(self):
        return {
            "node_id": self.node_id,
            "andar": self.andar,
            "tipo": self.tipo,
            "conexoes": list(self.conexoes),
            "feito": self.feito,
            "dificuldade": self.dificuldade,
            "dados": self.dados
        }

    def clone(self):
        return copy.deepcopy(self)


class MapSystem:
    """Gerador e gerenciador do mapa procedural em árvore (15 andares por Ato)."""

    def __init__(self, seed=None):
        self.seed = seed
        self.nos = {}  # node_id -> MapNode
        self.andares = {}  # andar -> [MapNode]
        self.no_atual = None
        self.gerar_mapa()

    def gerar_mapa(self):
        """Gera o grafo DAG com 15 andares conectado sem nós órfãos."""
        rng = random.Random(self.seed)
        self.nos.clear()
        self.andares.clear()

        # Andar 0: Bênção Inicial
        no_bencao = MapNode(node_id="f0_n0", andar=0, tipo="bencao", dificuldade="normal")
        self.nos[no_bencao.node_id] = no_bencao
        self.andares[0] = [no_bencao]

        # Andar 1: Combate Normal Inicial (2 lanes)
        n_lanes_f1 = 2
        nos_f1 = []
        for i in range(n_lanes_f1):
            no = MapNode(node_id=f"f1_n{i}", andar=1, tipo="combate", dificuldade="normal")
            self.nos[no.node_id] = no
            nos_f1.append(no)
            no_bencao.conexoes.append(no.node_id)
        self.andares[1] = nos_f1

        # Andares 2 a 14: Distribuição Procedural
        # Tipos possíveis: combate, elite, evento, loja, fogueira
        pool_tipos = [
            ("combate", "normal", 40),
            ("evento", "normal", 20),
            ("fogueira", "normal", 15),
            ("elite", "elite", 15),
            ("loja", "normal", 10)
        ]

        # Fogueiras garantidas nos andares 6 e 14 (pré-boss)
        for andar in range(2, 15):
            # 2 a 3 nós por andar
            num_nos = rng.randint(2, 3)
            nos_andar = []

            for i in range(num_nos):
                node_id = f"f{andar}_n{i}"

                if andar == 14:
                    # Andar 14: Fogueira de descanso antes do Boss
                    tipo, dif = "fogueira", "normal"
                elif andar == 6 and i == 0:
                    tipo, dif = "fogueira", "normal"
                elif andar == 7 and i == 0:
                    tipo, dif = "loja", "normal"
                elif andar >= 4 and rng.random() < 0.22:
                    tipo, dif = "elite", "elite"
                else:
                    # Roleta ponderada
                    r = rng.randint(1, 100)
                    cum = 0
                    tipo, dif = "combate", "normal"
                    for t, d, peso in pool_tipos:
                        cum += peso
                        if r <= cum:
                            tipo, dif = t, d
                            break

                no = MapNode(node_id=node_id, andar=andar, tipo=tipo, dificuldade=dif)
                self.nos[no.node_id] = no
                nos_andar.append(no)

            self.andares[andar] = nos_andar

            # Conecta andar anterior a este andar garantindo nenhuma órfã
            nos_anteriores = self.andares[andar - 1]
            for ant in nos_anteriores:
                # Cada nó anterior conecta com 1 a 2 nós próximos
                destinos = rng.sample(nos_andar, min(len(nos_andar), rng.randint(1, 2)))
                for dest in destinos:
                    if dest.node_id not in ant.conexoes:
                        ant.conexoes.append(dest.node_id)

            # Garante que todo nó deste andar tem pelo menos 1 nó anterior conectado a ele
            for dest in nos_andar:
                conectado = any(dest.node_id in ant.conexoes for ant in nos_anteriores)
                if not conectado:
                    ant_aleatorio = rng.choice(nos_anteriores)
                    ant_aleatorio.conexoes.append(dest.node_id)

        # Andar 15: Boss Final (Devorador de Mentes)
        no_boss = MapNode(node_id="f15_boss", andar=15, tipo="boss", dificuldade="boss")
        self.nos[no_boss.node_id] = no_boss
        self.andares[15] = [no_boss]

        # Conecta todos os nós do andar 14 ao Boss
        for no_14 in self.andares[14]:
            no_14.conexoes.append(no_boss.node_id)

        # Define nó atual como a bênção inicial
        self.no_atual = no_bencao

    def obter_nos_andar(self, andar):
        return self.andares.get(andar, [])

    def obter_proximos_nos_validos(self):
        """Retorna a lista de MapNode que o jogador pode visitar a partir do nó atual."""
        if not self.no_atual:
            return self.andares.get(0, [])
        return [self.nos[cid] for cid in self.no_atual.conexoes if cid in self.nos]

    def avancar_para(self, target_node_id):
        """Avança o jogador para o nó selecionado se a conexão for válida."""
        proximos = self.obter_proximos_nos_validos()
        for no in proximos:
            if no.node_id == target_node_id:
                if self.no_atual:
                    self.no_atual.feito = True
                self.no_atual = no
                return True
        return False

    def clone(self):
        novo = MapSystem.__new__(MapSystem)
        novo.seed = self.seed
        novo.nos = {k: v.clone() for k, v in self.nos.items()}
        novo.andares = {
            andar: [novo.nos[n.node_id] for n in lista]
            for andar, lista in self.andares.items()
        }
        novo.no_atual = novo.nos[self.no_atual.node_id] if self.no_atual else None
        return novo
