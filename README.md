# The Darkest Horizon

Jogo 2D do gênero roguelike deckbuilder desenvolvido em Python com PyGame e persistência em SQLite.

## Visão Geral

O jogador percorre uma masmorra gerada proceduralmente de 15 andares dividida em duas fases distintas:

- **Fase 1 (Andares 1 a 7) — Ruínas Sombrias:** combates contra criaturas das ruínas, eventos narrativos, fogueiras e lojas, culminando em um guardião de elite no andar 7.
- **Fase 2 (Andares 8 a 15) — Catedral Abissal:** ambientação própria com a mecânica de Pressão Abissal (perda de sanidade ao entrar em combate), novos inimigos, ondas duplas e o chefe final (Devorador de Mentes) no andar 15.

Durante as batalhas, o jogador gerencia energia, pontos de vida, bloqueio e um indicador de **Sanidade** (0 a 100). Conforme a sanidade diminui, o personagem entra nos estados *Perturbado* e *Insano*, ganhando bônus de ataque ao custo de sofrer mais dano e ter redução na eficácia de curas.

## Funcionalidades Implementadas

- **Menu Inicial completo:** entrada para nome do jogador, início de nova partida, carregamento de saves, seleção de dificuldade, consulta ao ranking e saída.
- **Três níveis de dificuldade (`difficulty.py`):**
  - **Fácil:** velocidade 1.0x, 1 inimigo por sala, sem limite de tempo por turno e multiplicador 1.0x de pontos.
  - **Médio:** velocidade 1.3x, ondas duplas na Fase 2, barreira inicial em inimigos avançados, limite de 45s por turno e multiplicador 1.5x.
  - **Difícil:** velocidade 1.7x, ondas duplas constantes, obstáculos iniciais (armadura e cartas de ferimento), limite de 25s por turno e multiplicador 2.0x.
- **Sistema de Save (`save_system.py`):** auto-save no Slot 1 a cada avanço de andar e salvamento manual em 3 slots (`saves/slot_1.json` a `slot_3.json`) acessível pelo menu de pausa (`ESC`), preservando mapa, baralho, relíquias, poções, estado do combate e pontuação.
- **Banco de Dados SQLite e Ranking (`database.py`):** armazena nome do jogador, pontuação, dificuldade, andar alcançado, resultado, tempo e data/hora em `ranking.db`, com tela de ranking filtrável por dificuldade.
- **Log de Execução e Erros (`logger.py`):** registra inicializações, partidas, falhas de carregamento de assets, exceções e tentativas inválidas de acesso ao banco de dados no arquivo `error.log`.
- **Áudio Procedural (`audio_manager.py`):** síntese em tempo real via PCM de efeitos sonoros e trilha ambiente sem arquivos externos de áudio.
- **Simulador Headless e IA (`run_headless.py`, `ai_combat_brain.py`, `ai_macro_brain.py`):** motor desacoplado da interface gráfica que permite executar simulações em lote para testes de balanceamento.

## Requisitos e Instalação

- Python 3.10 ou superior
- Dependências listadas em `requirements.txt` (`pygame` / `pygame-ce`)

```bash
git clone https://github.com/fsomacal/TheDarkestHorizon.git
cd TheDarkestHorizon
python -m venv .venv
source .venv/bin/activate  # No Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Como Executar

### Interface Gráfica (Modo Jogador)

```bash
python main.py
```

### Interface Gráfica com IA Autônoma

```bash
python main.py --ai --speed 0.35
```

### Benchmark Headless (Sem Interface Gráfica)

```bash
python main.py --headless --runs 30 --seed 42 --difficulty medio
```

## Controles

- **Mouse:** navegação nos menus, mapa procedural, seleção de cartas, compra na loja e uso de poções.
- **Teclas `1` a `9`:** joga a carta correspondente da mão.
- **`Espaço` ou `Enter`:** encerra o turno atual em combate.
- **`R`:** aciona o Reroll de mão (quando disponível).
- **`Q` / `E`:** usa a poção do slot 1 ou slot 2.
- **`D`:** abre/fecha a visualização do baralho.
- **`M`:** alterna mudo nos efeitos sonoros e música ambiente.
- **`A` ou `Tab`:** ativa/desativa a IA em tempo real.
- **`F11`:** alterna tela cheia.
- **`ESC`:** fecha modais ou abre o menu de pausa e salvamento.

## Testes Automatizados

```bash
python -m unittest discover tests
```

## Estrutura de Arquivos

```
TheDarkestHorizon/
├── assets/                 Spritesheets dos personagens e imagens de cenário
├── classes/                Entidades centrais (Personagem, Protagonista, Inimigo, Carta)
├── tests/                  Suíte de testes unitários (unittest)
├── ai_combat_brain.py      Heurística tática e rollout MCTS para combate
├── ai_macro_brain.py       Decisão estratégica de rotas, loja, fogueira e eventos
├── audio_manager.py        Sintetizador PCM de efeitos sonoros e trilha ambiente
├── blessings.py            Opções e aplicação das bênçãos iniciais
├── cartas_pool.py          Catálogo completo de cartas do jogo
├── database.py             Persistência e consultas do ranking em SQLite
├── difficulty.py           Configurações de dificuldade e fórmula de pontuação
├── events.py               Eventos narrativos e escolhas ramificadas
├── game_engine.py          Motor de regras e máquina de estados desacoplada
├── gui.py                  Loop principal, HUD, arena de combate e renderização PyGame
├── intent_system.py        Definição das intenções declaradas pelos inimigos
├── logger.py               Configuração do módulo logging gravando em error.log
├── main.py                 Ponto de entrada CLI (GUI, modo IA ou headless)
├── map_system.py           Geração procedural do grafo de andares e fases
├── potions.py              Definição e efeitos das poções
├── relics.py               Catálogo e ganchos passivos de relíquias
├── run_headless.py         Executor de simulações em lote sem interface gráfica
├── run_history.py          Registro auxiliar de estatísticas de partidas em JSON
├── save_system.py          Persistência de partida em andamento (slots) e baralho
├── sprite_manager.py       Carregamento, fatiamento e animação de spritesheets
├── synergy_engine.py       Pontuação de sinergia entre cartas do baralho
├── ui_screens.py           Telas de menu inicial, dificuldade, ranking, saves e pausa
├── vfx_manager.py          Partículas visuais e tremor de câmera
├── requirements.txt        Dependências Python do projeto
└── README.md               Documentação e manual de execução
```

## Autores

- Felipe Somacal
- Arthur Mattos
- Arthur Rigotti
