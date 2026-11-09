# 🌑 The Darkest Horizon

> **Roguelike Deckbuilder tático em Python com IA autônoma, síntese de áudio procedural e simulador estatístico headless.**

[![Python Version](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)
[![Engine](https://img.shields.io/badge/engine-Pygame%20%2F%20Headless-brightgreen.svg)](https://www.pygame.org/)
[![Tests](https://img.shields.io/badge/tests-29%20passed-success.svg)](#suíte-de-testes)

---

## 📌 Visão Geral

**The Darkest Horizon** é um jogo do gênero *Roguelike Deckbuilder* com inspirações góticas e Lovecraftianas (como *Slay the Spire* e *Darkest Dungeon*). O jogador escala uma masmorra procedural de 15 andares enfrentando inimigos comuns, elites e um chefe final, gerenciando cartas, energia, vida e um sistema de **Sanidade** de risco-recompensa.

Além do jogo interativo completo em interface gráfica (Pygame), o projeto implementa um **núcleo de estado desacoplado (`GameState` & `GameEngine`)**, permitindo que uma **Inteligência Artificial Autônoma** jogue tanto na interface gráfica quanto em um **simulador Headless de alta velocidade** (80+ partidas/segundo) para balanceamento estatístico.

---

## 🏗️ Arquitetura do Sistema

```mermaid
flowchart TD
    subgraph Core ["Núcleo de Regras (Desacoplado)"]
        GE[GameEngine] <--> GS[GameState]
        GS --> Player[Protagonista & Baralho]
        GS --> Enemy[Inimigo & Intenções]
        GS --> Map[MapSystem Procedural]
        GS --> Relics[Relíquias & Poções]
    end

    subgraph AI ["Inteligência Artificial"]
        ACB[AICombatBrain - Tática]
        AMB[AIMacroBrain - Estratégia]
        SYN[SynergyEngine - Análise de Decks]
        ACB --> GE
        AMB --> GE
        SYN --> AMB
    end

    subgraph Frontends ["Camadas de Execução"]
        GUI[gui.py - Pygame GUI + VFX + Áudio]
        HEADLESS[run_headless.py - Simulador / Benchmark]
        GE --> GUI
        GE --> HEADLESS
    end

    subgraph Persistence ["Persistência & Áudio"]
        SAVE[save_system.py - JSON com Auto-Heal]
        HIST[run_history.py - Telemetria e Recordes]
        AUD[audio_manager.py - Sintetizador Procedural PCM]
        GE --> SAVE
        GE --> HIST
        GUI --> AUD
    end
```

---

## 🎮 Mecânicas Principais

1. **Combate Baseado em Turnos & Cartas:** Ataques, defesas, rituais, compras e descartes com sistema de energia renovável.
2. **Eixo de Sanidade (Mecânica Autoral):**
   * **Estável (60-100%):** Comportamento padrão.
   * **Perturbado (30-59%):** Dano causado +25%, Dano sofrido +50%.
   * **Insanidade Grave (0-29%):** Dano causado +50%, Dano sofrido +100%, Eficácia de Cura reduzida em 50%.
3. **Mapa Procedural com Ramificações:** Escolha de rotas estratégicas entre Combates, Elites, Fogueiras (Cura/Forja), Lojas e Eventos misteriosos.
4. **Áudio Procedural em Tempo Real:** Sem necessidade de carregar centenas de arquivos de áudio externos; o `audio_manager.py` sintetiza ondas senoidais, ruído branco e decaimento exponencial diretamente via PCM em tempo real.
5. **Persistência com Auto-Recuperação:** Salvamento de estado com validação estrutural automática contra corrupção.

---

## 🚀 Como Executar

### Pré-requisitos

* Python 3.10 ou superior
* Dependências listadas no `requirements.txt`

### 1. Clonar e Instalar Dependências

```bash
git clone https://github.com/seu-usuario/TheDarkestHorizon.git
cd TheDarkestHorizon
pip install -r requirements.txt
```

### 2. Executar o Jogo Gráfico (Modo Jogador)

```bash
python main.py
```

### 3. Executar o Jogo com IA Autônoma (Demonstração Visual)

A IA assume o controle e joga em tempo real na tela do Pygame:

```bash
python main.py --ai --speed 0.35
```

### 4. Executar Benchmark Estatístico Headless (Sem Tela)

Simula partidas completas instantaneamente com métricas agregadas de vitória e balanceamento:

```bash
# Simula 20 partidas completas
python main.py --headless --runs 20

# Simula com semente determinística
python main.py --headless --runs 50 --seed 42
```

---

## 🧪 Suíte de Testes

O projeto conta com suíte de testes unitários automatizados cobrindo mecânicas, geração procedural, inteligência artificial e histórico:

```bash
python -m unittest discover tests
```

---

## 📂 Estrutura de Diretórios

```
TheDarkestHorizon/
├── assets/              # Spritesheets e artes dos personagens/cenários
├── classes/             # Modelos de domínio (Carta, Inimigo, Protagonista, Personagem)
├── tests/               # 29 Testes unitários automatizados
├── ai_combat_brain.py   # Heurística tática para turnos de combate
├── ai_macro_brain.py    # Heurística estratégica de navegação e compras
├── audio_manager.py     # Sintetizador procedural de efeitos sonoros
├── cartas_pool.py       # Catálogo e banco de cartas do jogo
├── game_engine.py       # Máquina de estados e regras desacopladas
├── gui.py               # Interface gráfica e renderizador Pygame
├── main.py              # Ponto de entrada CLI (GUI, IA ou Headless)
├── map_system.py        # Gerador procedural de grafo de mapa
├── run_headless.py      # Executor de simulação em lote de alto desempenho
├── run_history.py       # Persistência e telemetria de estatísticas
├── save_system.py       # Sistema de serialização resiliente JSON
├── synergy_engine.py    # Avaliador de sinergias de arquétipos do baralho
├── vfx_manager.py       # Gerenciador de partículas e screen-shake
├── requirements.txt     # Dependências externas do projeto
└── README.md            # Documentação técnica do projeto
```
