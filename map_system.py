import random
import copy


class MapNode:
    """Representa um nó no mapa procedural."""

    def __init__(self, node_id, andar, tipo, conexoes=None, feito=False, dificuldade="normal", dados=None):
        self.node_id = node_id
        self.andar = andar
        self.tipo = tipo
        self.conexoes = conexoes if conexoes is not None else []
        self.feito = feito
        self.dificuldade = dificuldade
        self.dados = dados if dados is not None else {}

    def to_dict(self):
        return {
            "node_id": self.node_id,
            "andar": self.andar,
            "tipo": self.tipo,
            "conexoes": list(self.conexoes),
            "feito": bool(self.feito),
            "dificuldade": self.dificuldade,
            "dados": dict(self.dados) if isinstance(self.dados, dict) else {},
        }

    @classmethod
    def from_dict(cls, dados):
        return cls(
            node_id=dados["node_id"],
            andar=int(dados["andar"]),
            tipo=dados["tipo"],
            conexoes=list(dados.get("conexoes", [])),
            feito=bool(dados.get("feito", False)),
            dificuldade=dados.get("dificuldade", "normal"),
            dados=dict(dados.get("dados", {})),
        )

    def clone(self):
        return copy.deepcopy(self)


class MapSystem:
    """Gerador e gerenciador do mapa procedural em grafo (15 andares divididos em 2 fases)."""

    def __init__(self, seed=None):
        self.seed = seed
        self.nos = {}
        self.andares = {}
        self.no_atual = None
        self.gerar_mapa()

    def gerar_mapa(self):
        """Gera o grafo DAG com 15 andares conectado sem nós órfãos."""
        rng = random.Random(self.seed)
        self.nos.clear()
        self.andares.clear()

        no_bencao = MapNode(node_id="f0_n0", andar=0, tipo="bencao", dificuldade="normal")
        self.nos[no_bencao.node_id] = no_bencao
        self.andares[0] = [no_bencao]

        n_lanes_f1 = 2
        nos_f1 = []
        for i in range(n_lanes_f1):
            no = MapNode(node_id=f"f1_n{i}", andar=1, tipo="combate", dificuldade="normal")
            self.nos[no.node_id] = no
            nos_f1.append(no)
            no_bencao.conexoes.append(no.node_id)
        self.andares[1] = nos_f1

        pool_tipos = [
            ("combate", "normal", 40),
            ("evento", "normal", 20),
            ("fogueira", "normal", 15),
            ("elite", "elite", 15),
            ("loja", "normal", 10),
        ]

        for andar in range(2, 15):
            if andar == 7:
                num_nos = 1
            else:
                num_nos = rng.randint(2, 3)

            nos_andar = []

            for i in range(num_nos):
                node_id = f"f{andar}_n{i}"

                if andar == 14:
                    tipo, dif = "fogueira", "normal"
                elif andar == 7:
                    tipo, dif = "elite", "elite"
                elif andar == 6 and i == 0:
                    tipo, dif = "fogueira", "normal"
                elif andar == 5 and i == 0:
                    tipo, dif = "loja", "normal"
                elif andar == 8 and i == 0:
                    tipo, dif = "loja", "normal"
                elif andar >= 4 and rng.random() < 0.22:
                    tipo, dif = "elite", "elite"
                else:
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

            nos_anteriores = self.andares[andar - 1]
            for ant in nos_anteriores:
                destinos = rng.sample(nos_andar, min(len(nos_andar), rng.randint(1, 2)))
                for dest in destinos:
                    if dest.node_id not in ant.conexoes:
                        ant.conexoes.append(dest.node_id)

            for dest in nos_andar:
                conectado = any(dest.node_id in ant.conexoes for ant in nos_anteriores)
                if not conectado:
                    ant_aleatorio = rng.choice(nos_anteriores)
                    ant_aleatorio.conexoes.append(dest.node_id)

        no_boss = MapNode(node_id="f15_boss", andar=15, tipo="boss", dificuldade="boss")
        self.nos[no_boss.node_id] = no_boss
        self.andares[15] = [no_boss]

        for no_14 in self.andares[14]:
            no_14.conexoes.append(no_boss.node_id)

        self.no_atual = no_bencao

    def obter_fase_atual(self):
        """Retorna 1 para Ruínas Sombrias (andares 0-7) ou 2 para Catedral Abissal (8-15)."""
        if not self.no_atual:
            return 1
        return 2 if self.no_atual.andar >= 8 else 1

    def obter_nome_fase(self):
        return "Fase 1: Ruínas Sombrias" if self.obter_fase_atual() == 1 else "Fase 2: Catedral Abissal"

    def obter_nos_andar(self, andar):
        return self.andares.get(andar, [])

    def obter_proximos_nos_validos(self):
        if not self.no_atual:
            return self.andares.get(0, [])
        return [self.nos[cid] for cid in self.no_atual.conexoes if cid in self.nos]

    def avancar_para(self, target_node_id):
        proximos = self.obter_proximos_nos_validos()
        for no in proximos:
            if no.node_id == target_node_id:
                if self.no_atual:
                    self.no_atual.feito = True
                self.no_atual = no
                return True
        return False

    def to_dict(self):
        return {
            "seed": self.seed,
            "no_atual_id": self.no_atual.node_id if self.no_atual else None,
            "nos": [no.to_dict() for no in self.nos.values()],
        }

    @classmethod
    def from_dict(cls, dados):
        obj = cls.__new__(cls)
        obj.seed = dados.get("seed")
        obj.nos = {}
        obj.andares = {}

        for no_data in dados.get("nos", []):
            no = MapNode.from_dict(no_data)
            obj.nos[no.node_id] = no
            obj.andares.setdefault(no.andar, []).append(no)

        for andar in obj.andares:
            obj.andares[andar].sort(key=lambda n: n.node_id)

        atual_id = dados.get("no_atual_id")
        obj.no_atual = obj.nos.get(atual_id) if atual_id else None
        return obj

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
