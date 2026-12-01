import pygame
from difficulty import listar_dificuldades, obter_dificuldade
from save_system import listar_slots_save, tem_save_partida


def render_start_screen(game, ui):
    screen = ui["screen"]
    WIDTH, HEIGHT = ui["WIDTH"], ui["HEIGHT"]
    fonts = ui["fonts"]
    colors = ui["colors"]
    draw_round_rect = ui["draw_round_rect"]
    draw_button = ui["draw_button"]
    get_scene_background = ui["get_scene_background"]
    run_history = ui["run_history"]

    bg_scene = get_scene_background("Cathedral", darken=145)
    if bg_scene:
        screen.blit(bg_scene, (0, 0))
    else:
        screen.fill(colors["BG"])

    for i in range(6):
        alpha_rect = pygame.Rect(
            90 - i * 10,
            60 - i * 6,
            WIDTH - 180 + i * 20,
            HEIGHT - 120 + i * 12,
        )
        pygame.draw.rect(
            screen,
            (20 + i * 2, 22 + i * 2, 32 + i * 2),
            alpha_rect,
            1,
        )

    game.render_text(
        screen,
        "THE DARKEST HORIZON",
        fonts["title"],
        colors["WHITE"],
        WIDTH // 2,
        82,
        center=True,
    )
    game.render_text(
        screen,
        "SANIDADE  •  SACRIFÍCIO  •  CAOS",
        fonts["medium"],
        colors["PURPLE"],
        WIDTH // 2,
        130,
        center=True,
    )

    try:
        hist = run_history.carregar_historico()
        st = hist.get("stats", {})
        runs_tot = st.get("runs_totais", 0)
        vits = st.get("vitorias", 0)
        recorde = st.get("andar_maximo", 0)
        if runs_tot > 0:
            stats_tag = f"HISTÓRICO: {runs_tot} PARTIDAS  •  {vits} VITÓRIAS  •  RECORDE: ANDAR {recorde}/15"
            sw = fonts["tiny"].size(stats_tag)[0] + 24
            s_rect = pygame.Rect(WIDTH // 2 - sw // 2, 162, sw, 26)
            draw_round_rect(screen, (22, 24, 34), s_rect, 6, (80, 85, 110), 1)
            game.render_text(screen, stats_tag, fonts["tiny"], colors["GOLD"], WIDTH // 2, 175, center=True)
    except Exception:
        pass

    if hasattr(game, "heroi_sprite") and game.heroi_sprite:
        game.heroi_sprite.update()
        game.heroi_sprite.draw(screen, WIDTH // 2 - 330, 560)

    mouse_pos = pygame.mouse.get_pos()

    panel_w = 420
    panel_x = WIDTH // 2 - panel_w // 2
    name_y = 212
    game.render_text(screen, "NOME DO JOGADOR:", fonts["tiny"], colors["GRAY"], panel_x, name_y)

    name_box = pygame.Rect(panel_x, name_y + 20, panel_w, 40)
    editing = getattr(game, "editando_nome", False)
    box_border = colors["GOLD"] if editing else (colors["CYAN"] if name_box.collidepoint(mouse_pos) else (75, 80, 105))
    draw_round_rect(screen, (20, 22, 32), name_box, 8, box_border, 2 if editing else 1)

    nome_exibido = getattr(game, "nome_jogador", "Viajante")
    if editing and (pygame.time.get_ticks() // 450) % 2 == 0:
        nome_exibido += "|"
    game.render_text(
        screen,
        nome_exibido or "Digite seu nome...",
        fonts["small"],
        colors["WHITE"] if nome_exibido else colors["GRAY"],
        name_box.centerx,
        name_box.centery,
        center=True,
    )

    diff_cfg = obter_dificuldade(getattr(game, "dificuldade", "medio"))
    diff_info = f"Dificuldade Atual: {diff_cfg.nome.upper()}  ({diff_cfg.multiplicador_pontuacao:.1f}x Pontos)"
    game.render_text(screen, diff_info, fonts["tiny"], colors["CYAN"], WIDTH // 2, 290, center=True)

    has_save = tem_save_partida()
    btn_w = 340
    btn_h = 52
    btn_x = WIDTH // 2 - btn_w // 2
    start_y = 320
    gap = 64

    btn_iniciar = draw_button(
        "INICIAR JOGO",
        btn_x,
        start_y,
        btn_w,
        btn_h,
        hover=pygame.Rect(btn_x, start_y, btn_w, btn_h).collidepoint(mouse_pos),
        accent_color=colors["GOLD"],
    )

    btn_continuar = draw_button(
        "CONTINUAR / CARREGAR SAVE" if has_save else "CARREGAR SAVE (VAZIO)",
        btn_x,
        start_y + gap,
        btn_w,
        btn_h,
        hover=pygame.Rect(btn_x, start_y + gap, btn_w, btn_h).collidepoint(mouse_pos),
        enabled=has_save,
        accent_color=colors["CYAN"] if has_save else None,
    )

    btn_dificuldade = draw_button(
        f"SELECIONAR DIFICULDADE ({diff_cfg.nome.upper()})",
        btn_x,
        start_y + gap * 2,
        btn_w,
        btn_h,
        hover=pygame.Rect(btn_x, start_y + gap * 2, btn_w, btn_h).collidepoint(mouse_pos),
    )

    btn_ranking = draw_button(
        "VER RANKING",
        btn_x,
        start_y + gap * 3,
        btn_w,
        btn_h,
        hover=pygame.Rect(btn_x, start_y + gap * 3, btn_w, btn_h).collidepoint(mouse_pos),
    )

    btn_sair = draw_button(
        "SAIR",
        btn_x,
        start_y + gap * 4,
        btn_w,
        btn_h,
        hover=pygame.Rect(btn_x, start_y + gap * 4, btn_w, btn_h).collidepoint(mouse_pos),
    )

    game.render_text(
        screen,
        "Atalhos: [1-9] Cartas  •  [Espaço] Fim do Turno  •  [R] Reroll  •  [ESC] Pausa/Salvar",
        fonts["tiny"],
        colors["GRAY"],
        WIDTH // 2,
        HEIGHT - 32,
        center=True,
    )

    return {
        "name_box": name_box,
        "iniciar": btn_iniciar,
        "continuar": btn_continuar,
        "dificuldade": btn_dificuldade,
        "ranking": btn_ranking,
        "sair": btn_sair,
    }


def render_difficulty_screen(game, ui):
    screen = ui["screen"]
    WIDTH, HEIGHT = ui["WIDTH"], ui["HEIGHT"]
    fonts = ui["fonts"]
    colors = ui["colors"]
    draw_round_rect = ui["draw_round_rect"]
    draw_button = ui["draw_button"]

    screen.fill(colors["BG"])
    game.render_text(screen, "SELECIONAR DIFICULDADE", fonts["title"], colors["GOLD"], WIDTH // 2, 75, center=True)
    game.render_text(
        screen,
        "A dificuldade altera a velocidade do jogo, quantidade de inimigos/obstáculos e o tempo limite por turno.",
        fonts["small"],
        colors["GRAY"],
        WIDTH // 2,
        125,
        center=True,
    )

    difs = listar_dificuldades()
    card_w = 320
    card_h = 390
    gap = 34
    total_w = len(difs) * card_w + (len(difs) - 1) * gap
    start_x = (WIDTH - total_w) // 2
    y = 185

    mouse_pos = pygame.mouse.get_pos()
    atual_id = obter_dificuldade(getattr(game, "dificuldade", "medio")).id
    card_rects = []

    accent_map = {
        "facil": colors["GREEN"],
        "medio": colors["CYAN"],
        "dificil": colors["RED"],
    }

    for i, cfg in enumerate(difs):
        x = start_x + i * (card_w + gap)
        rect = pygame.Rect(x, y, card_w, card_h)
        selected = (cfg.id == atual_id)
        hover = rect.collidepoint(mouse_pos)
        col = accent_map.get(cfg.id, colors["GOLD"])

        bg = (32, 36, 50) if (selected or hover) else colors["PANEL"]
        border = colors["GOLD"] if selected else (col if hover else (65, 70, 92))
        draw_round_rect(screen, bg, rect, 14, border, 3 if selected else 2)

        game.render_text(screen, cfg.nome.upper(), fonts["large"], col, rect.centerx, rect.y + 42, center=True)
        if selected:
            badge = pygame.Rect(rect.centerx - 65, rect.y + 72, 130, 22)
            draw_round_rect(screen, (45, 38, 18), badge, 6, colors["GOLD"], 1)
            game.render_text(screen, "SELECIONADA", fonts["tiny"], colors["GOLD"], badge.centerx, badge.centery, center=True)

        game.render_text(screen, cfg.descricao, fonts["tiny"], colors["GRAY"], rect.centerx, rect.y + 115, center=True, max_width=card_w - 36)

        pygame.draw.line(screen, (50, 54, 72), (rect.x + 24, rect.y + 165), (rect.right - 24, rect.y + 165), 1)

        tempo_str = f"{int(cfg.tempo_limite_turno)}s por turno" if cfg.tempo_limite_turno else "Livre (Sem limite)"
        onda_str = "1 inimigo/sala" if cfg.inimigos_fase_2 == 1 else (
            "Ondas duplas na Fase 2" if cfg.id == "medio" else "Ondas duplas (Fases 1 e 2)"
        )
        obs_str = "Nenhum" if cfg.obstaculos_iniciais == 0 else (
            "Barreira em Elites/Fase 2" if cfg.obstaculos_iniciais == 1 else "Barreira + Ferimentos"
        )

        linhas = [
            ("Velocidade do Jogo:", f"{cfg.velocidade_jogo:.1f}x"),
            ("Inimigos / Sala:", onda_str),
            ("Obstáculos:", obs_str),
            ("Atributos Inimigos:", f"HP {int(cfg.mult_hp_inimigo*100)}% | Dano {int(cfg.mult_dano_inimigo*100)}%"),
            ("Tempo Limite:", tempo_str),
            ("Pontuação:", f"{cfg.multiplicador_pontuacao:.1f}x"),
        ]

        ly = rect.y + 185
        for titulo_l, val_l in linhas:
            game.render_text(screen, titulo_l, fonts["tiny"], colors["GRAY"], rect.x + 24, ly)
            game.render_text(screen, val_l, fonts["tiny"], colors["WHITE"], rect.x + 24, ly + 16)
            ly += 34

        card_rects.append((rect, cfg))

    btn_voltar = draw_button(
        "VOLTAR AO MENU",
        WIDTH // 2 - 130,
        HEIGHT - 95,
        260,
        52,
        hover=pygame.Rect(WIDTH // 2 - 130, HEIGHT - 95, 260, 52).collidepoint(mouse_pos),
        accent_color=colors["GOLD"],
    )

    return card_rects, btn_voltar


def render_ranking_screen(game, ui, ranking_db):
    screen = ui["screen"]
    WIDTH, HEIGHT = ui["WIDTH"], ui["HEIGHT"]
    fonts = ui["fonts"]
    colors = ui["colors"]
    draw_round_rect = ui["draw_round_rect"]
    draw_button = ui["draw_button"]

    screen.fill(colors["BG"])
    game.render_text(screen, "RANKING DOS VIAJANTES", fonts["title"], colors["GOLD"], WIDTH // 2, 58, center=True)
    game.render_text(screen, "Melhores pontuações registradas no banco de dados local (SQLite)", fonts["small"], colors["GRAY"], WIDTH // 2, 102, center=True)

    mouse_pos = pygame.mouse.get_pos()
    filtros = ["TODAS", "Fácil", "Médio", "Difícil"]
    filtro_atual = getattr(game, "ranking_filtro", "TODAS")
    filter_rects = []

    fx_start = WIDTH // 2 - 230
    for idx, f_nome in enumerate(filtros):
        fr = pygame.Rect(fx_start + idx * 118, 128, 108, 32)
        ativo = (filtro_atual == f_nome)
        f_hover = fr.collidepoint(mouse_pos)
        draw_round_rect(
            screen,
            (46, 40, 24) if ativo else ((34, 38, 52) if f_hover else colors["PANEL"]),
            fr,
            7,
            colors["GOLD"] if ativo else (colors["CYAN"] if f_hover else (70, 75, 95)),
            2 if ativo else 1,
        )
        game.render_text(screen, f_nome.upper(), fonts["tiny"], colors["GOLD"] if ativo else colors["WHITE"], fr.centerx, fr.centery, center=True)
        filter_rects.append((fr, f_nome))

    table_rect = pygame.Rect(70, 175, WIDTH - 140, 495)
    draw_round_rect(screen, colors["PANEL"], table_rect, 12, (60, 65, 88), 2)

    headers = [
        ("#", 95),
        ("JOGADOR", 155),
        ("PONTOS", 395),
        ("DIFICULDADE", 515),
        ("ANDAR", 660),
        ("RESULTADO", 770),
        ("DATA / HORA", 920),
    ]
    for h_txt, hx in headers:
        game.render_text(screen, h_txt, fonts["tiny"], colors["GOLD"], hx, 195)

    pygame.draw.line(screen, (55, 60, 82), (88, 218), (WIDTH - 88, 218), 1)

    registros = ranking_db.obter_ranking(limite=10, dificuldade=None if filtro_atual == "TODAS" else filtro_atual)
    if not registros:
        game.render_text(
            screen,
            "Nenhum registro encontrado para este filtro. Conclua uma jornada para entrar no ranking!",
            fonts["medium"],
            colors["GRAY"],
            WIDTH // 2,
            400,
            center=True,
        )
    else:
        row_y = 232
        for pos, reg in enumerate(registros, start=1):
            row_r = pygame.Rect(88, row_y, WIDTH - 176, 38)
            bg_r = (28, 31, 44) if pos % 2 == 1 else (22, 24, 34)
            draw_round_rect(screen, bg_r, row_r, 6)

            pos_col = colors["GOLD"] if pos == 1 else (colors["CYAN"] if pos <= 3 else colors["WHITE"])
            res_txt = "VITÓRIA" if reg.get("vitoria") else "DERROTA"
            res_col = colors["GREEN"] if reg.get("vitoria") else colors["RED"]

            game.render_text(screen, f"{pos}º", fonts["small"], pos_col, 95, row_y + 10)
            game.render_text(screen, str(reg.get("nome_jogador", ""))[:20], fonts["small"], colors["WHITE"], 155, row_y + 10)
            game.render_text(screen, f"{reg.get('pontuacao', 0):,}".replace(",", "."), fonts["small"], colors["GOLD"], 395, row_y + 10)
            game.render_text(screen, reg.get("dificuldade", ""), fonts["small"], colors["CYAN"], 515, row_y + 10)
            game.render_text(screen, f"{reg.get('andar_alcancado', 0)}/15", fonts["small"], colors["WHITE"], 665, row_y + 10)
            game.render_text(screen, res_txt, fonts["small"], res_col, 770, row_y + 10)
            game.render_text(screen, reg.get("data_hora", ""), fonts["tiny"], colors["GRAY"], 920, row_y + 12)
            row_y += 43

    btn_voltar = draw_button(
        "VOLTAR AO MENU",
        WIDTH // 2 - 130,
        HEIGHT - 90,
        260,
        52,
        hover=pygame.Rect(WIDTH // 2 - 130, HEIGHT - 90, 260, 52).collidepoint(mouse_pos),
        accent_color=colors["GOLD"],
    )

    return filter_rects, btn_voltar


def render_saves_screen(game, ui):
    screen = ui["screen"]
    WIDTH, HEIGHT = ui["WIDTH"], ui["HEIGHT"]
    fonts = ui["fonts"]
    colors = ui["colors"]
    draw_round_rect = ui["draw_round_rect"]
    draw_button = ui["draw_button"]

    screen.fill(colors["BG"])
    game.render_text(screen, "CARREGAR PARTIDA SALVA", fonts["title"], colors["CYAN"], WIDTH // 2, 70, center=True)
    game.render_text(screen, "Selecione um slot salvo para retomar sua descida exatamente de onde parou.", fonts["small"], colors["GRAY"], WIDTH // 2, 118, center=True)

    slots = listar_slots_save()
    mouse_pos = pygame.mouse.get_pos()
    acoes = []

    card_w = 780
    card_h = 120
    start_x = WIDTH // 2 - card_w // 2
    start_y = 175

    for idx, info in enumerate(slots):
        y = start_y + idx * 145
        rect = pygame.Rect(start_x, y, card_w, card_h)
        ocupado = info.get("ocupado", False)
        slot_num = info["slot"]

        draw_round_rect(screen, colors["PANEL_2"] if ocupado else colors["PANEL"], rect, 12, colors["CYAN"] if ocupado else (60, 64, 82), 2 if ocupado else 1)

        titulo_slot = f"SLOT {slot_num}" + (" (AUTO-SAVE)" if slot_num == 1 else "")
        game.render_text(screen, titulo_slot, fonts["medium"], colors["GOLD"] if ocupado else colors["GRAY"], rect.x + 24, rect.y + 18)

        if ocupado:
            det1 = f"Jogador: {info['nome_jogador']}   •   Dificuldade: {info['dificuldade_nome']}   •   Fase {info['fase']} (Andar {info['andar']}/15)"
            det2 = f"HP: {info['vida']}/{info['vida_maxima']}   •   Pontuação: {info['pontuacao']}   •   Salvo em: {info['data_hora']}"
            game.render_text(screen, det1, fonts["small"], colors["WHITE"], rect.x + 24, rect.y + 52)
            game.render_text(screen, det2, fonts["tiny"], colors["GRAY"], rect.x + 24, rect.y + 82)

            btn_load_r = pygame.Rect(rect.right - 260, rect.y + 34, 130, 48)
            btn_load = draw_button(
                "CARREGAR",
                btn_load_r.x,
                btn_load_r.y,
                btn_load_r.w,
                btn_load_r.h,
                hover=btn_load_r.collidepoint(mouse_pos),
                accent_color=colors["GOLD"],
            )

            btn_del_r = pygame.Rect(rect.right - 118, rect.y + 34, 98, 48)
            btn_del = draw_button(
                "APAGAR",
                btn_del_r.x,
                btn_del_r.y,
                btn_del_r.w,
                btn_del_r.h,
                hover=btn_del_r.collidepoint(mouse_pos),
            )
            acoes.append(("load", slot_num, btn_load))
            acoes.append(("delete", slot_num, btn_del))
        else:
            game.render_text(screen, "Slot vazio — nenhuma partida salva neste espaço.", fonts["small"], colors["DARK_GRAY"], rect.x + 24, rect.y + 58)

    btn_voltar = draw_button(
        "VOLTAR AO MENU",
        WIDTH // 2 - 130,
        HEIGHT - 95,
        260,
        52,
        hover=pygame.Rect(WIDTH // 2 - 130, HEIGHT - 95, 260, 52).collidepoint(mouse_pos),
    )

    return acoes, btn_voltar


def render_pause_modal(game, ui):
    screen = ui["screen"]
    WIDTH, HEIGHT = ui["WIDTH"], ui["HEIGHT"]
    fonts = ui["fonts"]
    colors = ui["colors"]
    draw_round_rect = ui["draw_round_rect"]
    draw_button = ui["draw_button"]

    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((6, 7, 12, 200))
    screen.blit(overlay, (0, 0))

    modal_w, modal_h = 460, 460
    mx, my = WIDTH // 2 - modal_w // 2, HEIGHT // 2 - modal_h // 2
    modal_rect = pygame.Rect(mx, my, modal_w, modal_h)
    draw_round_rect(screen, colors["PANEL"], modal_rect, 14, colors["GOLD"], 2)

    game.render_text(screen, "MENU DE PAUSA", fonts["large"], colors["GOLD"], WIDTH // 2, my + 40, center=True)
    game.render_text(screen, "Salve seu progresso para continuar depois.", fonts["tiny"], colors["GRAY"], WIDTH // 2, my + 72, center=True)

    mouse_pos = pygame.mouse.get_pos()
    bw, bh = 360, 46
    bx = WIDTH // 2 - bw // 2

    btn_retomar = draw_button("RETOMAR PARTIDA", bx, my + 100, bw, bh, hover=pygame.Rect(bx, my + 100, bw, bh).collidepoint(mouse_pos), accent_color=colors["GOLD"])
    btn_s1 = draw_button("SALVAR NO SLOT 1 (AUTO)", bx, my + 160, bw, bh, hover=pygame.Rect(bx, my + 160, bw, bh).collidepoint(mouse_pos), accent_color=colors["CYAN"])
    btn_s2 = draw_button("SALVAR NO SLOT 2", bx, my + 218, bw, bh, hover=pygame.Rect(bx, my + 218, bw, bh).collidepoint(mouse_pos), accent_color=colors["CYAN"])
    btn_s3 = draw_button("SALVAR NO SLOT 3", bx, my + 276, bw, bh, hover=pygame.Rect(bx, my + 276, bw, bh).collidepoint(mouse_pos), accent_color=colors["CYAN"])
    btn_menu = draw_button("SALVAR E VOLTAR AO MENU", bx, my + 340, bw, bh, hover=pygame.Rect(bx, my + 340, bw, bh).collidepoint(mouse_pos))
    btn_sair = draw_button("SAIR PARA O MENU (SEM SALVAR)", bx, my + 398, bw, 42, hover=pygame.Rect(bx, my + 398, bw, 42).collidepoint(mouse_pos))

    return {
        "retomar": btn_retomar,
        "slot_1": btn_s1,
        "slot_2": btn_s2,
        "slot_3": btn_s3,
        "salvar_menu": btn_menu,
        "menu_sem_salvar": btn_sair,
    }
