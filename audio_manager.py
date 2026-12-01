import math
import struct
import array
import pygame
from logger import registrar_aviso, registrar_erro, registrar_info

_AUDIO_INITIALIZED = False
_SFX_CACHE = {}
_AMBIENT_TRACK = None
_AMBIENT_CHANNEL = None
_MUTED = False
_VOLUME = 0.75
_MUSIC_VOLUME = 0.28


def inicializar_audio():
    """Inicializa o pygame.mixer se disponível e pré-compila os sintetizadores de áudio."""
    global _AUDIO_INITIALIZED
    if _AUDIO_INITIALIZED:
        return True

    try:
        if not pygame.mixer.get_init():
            pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
        pygame.mixer.set_num_channels(16)
        pygame.mixer.set_reserved(1)
        _AUDIO_INITIALIZED = True
        _precompilar_efeitos()
        registrar_info("audio_manager", "Sistema de áudio procedural inicializado com sucesso.")
        return True
    except Exception as e:
        _AUDIO_INITIALIZED = False
        registrar_erro("audio_manager", f"Falha ao inicializar mixer de áudio: {e}")
        return False


def alternar_mudo():
    """Alterna o estado de mudo do áudio e da trilha ambiente."""
    global _MUTED
    _MUTED = not _MUTED
    if _AMBIENT_CHANNEL is not None:
        try:
            _AMBIENT_CHANNEL.set_volume(0.0 if _MUTED else _MUSIC_VOLUME)
        except Exception as e:
            registrar_erro("audio_manager", f"Falha ao ajustar volume da trilha ambiente: {e}")
    return _MUTED


def esta_mutado():
    return _MUTED


def _criar_som_pcm(amostras, sample_rate=44100):
    """Converte lista de floats (-1.0 a 1.0) em pygame.mixer.Sound estereofônico 16-bit."""
    buffer = array.array("h")
    for sample in amostras:
        # Clamping e conversão para signed 16-bit (-32767 a 32767)
        val = int(max(-1.0, min(1.0, sample)) * 32760)
        buffer.append(val)  # Canal Esquerdo
        buffer.append(val)  # Canal Direito
    try:
        raw_bytes = buffer.tobytes()
        return pygame.mixer.Sound(buffer=raw_bytes)
    except Exception:
        return None


def _sintetizar_ataque_espada():
    """Swoosh metálico cortante com modulação de frequência rápida e decaimento exponencial."""
    sample_rate = 44100
    duracao = 0.18
    num_samples = int(sample_rate * duracao)
    amostras = []

    f_inicial = 900.0
    f_final = 180.0

    for i in range(num_samples):
        t = i / sample_rate
        progresso = i / num_samples
        # Varredura de frequência descendente exponencial
        freq = f_inicial * math.exp(-t * 12.0) + f_final
        envelope = math.sin(math.pi * (1.0 - progresso) ** 0.5)

        # Ruído branco com filtro passa-baixa leve adicionado para efeito de lâmina no ar
        import random
        ruido = (random.random() * 2.0 - 1.0) * 0.35 * (1.0 - progresso)
        onda = math.sin(2.0 * math.pi * freq * t) * 0.65 + ruido

        amostras.append(onda * envelope * 0.7)

    return _criar_som_pcm(amostras)


def _sintetizar_impacto_pesado():
    """Impacto profundo de dano com sub-grave potente e estalo."""
    sample_rate = 44100
    duracao = 0.28
    num_samples = int(sample_rate * duracao)
    amostras = []

    for i in range(num_samples):
        t = i / sample_rate
        envelope = math.exp(-t * 14.0)
        freq = 150.0 * math.exp(-t * 22.0) + 45.0
        onda = math.sin(2.0 * math.pi * freq * t)

        # Distorção harmônica suave para peso
        onda = math.tanh(onda * 2.2)

        amostras.append(onda * envelope * 0.9)

    return _criar_som_pcm(amostras)


def _sintetizar_escudo_metal():
    """Clang metálico ressonante de escudo absorvendo impacto."""
    sample_rate = 44100
    duracao = 0.32
    num_samples = int(sample_rate * duracao)
    amostras = []

    # Frequências harmônicas metálicas (Inharmônicos de sino / placa de ferro)
    f1, f2, f3 = 540.0, 920.0, 1480.0

    for i in range(num_samples):
        t = i / sample_rate
        env = math.exp(-t * 11.0)
        onda = (
            math.sin(2.0 * math.pi * f1 * t) * 0.5 +
            math.sin(2.0 * math.pi * f2 * t) * 0.35 +
            math.sin(2.0 * math.pi * f3 * t) * 0.2
        )
        amostras.append(onda * env * 0.75)

    return _criar_som_pcm(amostras)


def _sintetizar_cura_magica():
    """Arpeggio celestial ascendente brilhante com harmônicos suaves."""
    sample_rate = 44100
    duracao = 0.42
    num_samples = int(sample_rate * duracao)
    amostras = []

    notas = [523.25, 659.25, 783.99, 1046.50]  # C5, E5, G5, C6

    for i in range(num_samples):
        t = i / sample_rate
        nota_idx = min(len(notas) - 1, int((t / duracao) * len(notas)))
        freq = notas[nota_idx]
        t_nota = t - (nota_idx * (duracao / len(notas)))
        env_nota = math.exp(-t_nota * 12.0)
        onda = math.sin(2.0 * math.pi * freq * t) + math.sin(4.0 * math.pi * freq * t) * 0.25
        amostras.append(onda * env_nota * 0.55)

    return _criar_som_pcm(amostras)


def _sintetizar_insanidade_uivo():
    """Zumbido abissal dissonante e perturbador com tritom sombrio."""
    sample_rate = 44100
    duracao = 0.55
    num_samples = int(sample_rate * duracao)
    amostras = []

    # Trítono dissonante (Diabolus in Musica): 110Hz e 155.56Hz (Dó / Fá sustenido)
    for i in range(num_samples):
        t = i / sample_rate
        env = math.sin(math.pi * (t / duracao)) ** 0.5
        lfo = math.sin(2.0 * math.pi * 5.0 * t) * 0.3 + 1.0  # Modulação pulsante
        onda = (
            math.sin(2.0 * math.pi * 110.0 * t) * 0.5 +
            math.sin(2.0 * math.pi * 155.56 * t) * 0.4 +
            math.sin(2.0 * math.pi * 220.0 * t) * 0.2
        )
        amostras.append(onda * env * lfo * 0.6)

    return _criar_som_pcm(amostras)


def _sintetizar_pocao():
    """Pop de rolha seguido de borbulho aquático."""
    sample_rate = 44100
    duracao = 0.25
    num_samples = int(sample_rate * duracao)
    amostras = []

    for i in range(num_samples):
        t = i / sample_rate
        if t < 0.05:
            # Estalo/Pop inicial
            pop_env = math.exp(-t * 90.0)
            onda = math.sin(2.0 * math.pi * (400.0 + t * 4000.0) * t) * pop_env
        else:
            # Borbulho líquido
            t_b = t - 0.05
            b_env = math.exp(-t_b * 16.0)
            f_bubble = 650.0 + math.sin(2.0 * math.pi * 40.0 * t_b) * 220.0
            onda = math.sin(2.0 * math.pi * f_bubble * t_b) * b_env * 0.6
        amostras.append(onda * 0.75)

    return _criar_som_pcm(amostras)


def _sintetizar_forja_bigorna():
    """Martelada nítida em bigorna com ressonância dourada."""
    sample_rate = 44100
    duracao = 0.45
    num_samples = int(sample_rate * duracao)
    amostras = []

    for i in range(num_samples):
        t = i / sample_rate
        env = math.exp(-t * 9.0)
        # Ataque metálico agudo
        onda = (
            math.sin(2.0 * math.pi * 1320.0 * t) * 0.6 +
            math.sin(2.0 * math.pi * 2640.0 * t) * 0.3 +
            math.sin(2.0 * math.pi * 660.0 * t) * 0.4
        )
        amostras.append(onda * env * 0.7)

    return _criar_som_pcm(amostras)


def _sintetizar_ui_click():
    """Clique sutil de interface e toque de carta."""
    sample_rate = 44100
    duracao = 0.04
    num_samples = int(sample_rate * duracao)
    amostras = []

    for i in range(num_samples):
        t = i / sample_rate
        env = math.exp(-t * 80.0)
        onda = math.sin(2.0 * math.pi * 1200.0 * t)
        amostras.append(onda * env * 0.35)

    return _criar_som_pcm(amostras)


def _sintetizar_vitoria():
    """Fanfarra triunfal curta em acorde maior ressonante."""
    sample_rate = 44100
    duracao = 0.65
    num_samples = int(sample_rate * duracao)
    amostras = []

    # Dó maior triunfante
    notas = [392.0, 523.25, 659.25, 783.99, 1046.50]

    for i in range(num_samples):
        t = i / sample_rate
        idx = min(len(notas) - 1, int((t / 0.35) * len(notas)))
        freq = notas[idx]
        env = math.exp(-((t - 0.35 * idx / len(notas)) * 7.0)) if t >= 0.35 * idx / len(notas) else 0.0
        onda = math.sin(2.0 * math.pi * freq * t) + math.sin(4.0 * math.pi * freq * t) * 0.2
        amostras.append(onda * min(1.0, env) * 0.5)

    return _criar_som_pcm(amostras)


def _sintetizar_trilha_ambiente():
    """Gera uma trilha sombria minimalista em loop sem emendas (8 segundos)."""
    sample_rate = 22050
    duracao = 8.0
    num_samples = int(sample_rate * duracao)
    amostras = []

    # Frequências em Lá menor sombrio perfeitamente periódicas na janela de 8s
    f_drone = 55.0
    f_quinta = 82.5
    f_terca = 130.75

    for i in range(num_samples):
        t = i / sample_rate
        lfo = 0.5 + 0.5 * math.sin(2.0 * math.pi * (t / duracao))
        pulso = 0.5 + 0.5 * math.sin(2.0 * math.pi * (2.0 * t / duracao))
        onda = (
            math.sin(2.0 * math.pi * f_drone * t) * 0.45 +
            math.sin(2.0 * math.pi * f_quinta * t) * (0.25 * lfo) +
            math.sin(2.0 * math.pi * f_terca * t) * (0.18 * pulso)
        )
        amostras.append(onda * 0.35)

    buffer = array.array("h")
    for sample in amostras:
        val = int(max(-1.0, min(1.0, sample)) * 32760)
        buffer.append(val)
        buffer.append(val)
    try:
        return pygame.mixer.Sound(buffer=buffer.tobytes())
    except Exception as e:
        registrar_erro("audio_manager", f"Erro ao sintetizar trilha ambiente: {e}")
        return None


def iniciar_musica_ambiente():
    """Inicia a reprodução contínua da trilha sonora ambiente."""
    global _AMBIENT_TRACK, _AMBIENT_CHANNEL
    if not _AUDIO_INITIALIZED:
        return False
    try:
        if _AMBIENT_TRACK is None:
            _AMBIENT_TRACK = _sintetizar_trilha_ambiente()
        if _AMBIENT_TRACK is None:
            return False
        if _AMBIENT_CHANNEL is None or not _AMBIENT_CHANNEL.get_busy():
            _AMBIENT_CHANNEL = pygame.mixer.Channel(0)
            _AMBIENT_CHANNEL.set_volume(0.0 if _MUTED else _MUSIC_VOLUME)
            _AMBIENT_CHANNEL.play(_AMBIENT_TRACK, loops=-1)
        return True
    except Exception as e:
        registrar_erro("audio_manager", f"Erro ao iniciar trilha ambiente: {e}")
        return False


def parar_musica_ambiente():
    global _AMBIENT_CHANNEL
    if _AMBIENT_CHANNEL is not None:
        try:
            _AMBIENT_CHANNEL.stop()
        except Exception:
            pass


def _precompilar_efeitos():
    """Gera em memória todos os efeitos sonoros para reprodução com latência zero."""
    global _SFX_CACHE
    try:
        _SFX_CACHE["sword"] = _sintetizar_ataque_espada()
        _SFX_CACHE["heavy_hit"] = _sintetizar_impacto_pesado()
        _SFX_CACHE["shield"] = _sintetizar_escudo_metal()
        _SFX_CACHE["heal"] = _sintetizar_cura_magica()
        _SFX_CACHE["madness"] = _sintetizar_insanidade_uivo()
        _SFX_CACHE["potion"] = _sintetizar_pocao()
        _SFX_CACHE["forge"] = _sintetizar_forja_bigorna()
        _SFX_CACHE["click"] = _sintetizar_ui_click()
        _SFX_CACHE["victory"] = _sintetizar_vitoria()
    except Exception as e:
        registrar_erro("audio_manager", f"Erro ao pré-compilar efeitos sonoros: {e}")


def tocar_som(nome_sfx):
    """Reproduz um som procedural se o áudio estiver habilitado."""
    if _MUTED or not _AUDIO_INITIALIZED:
        return

    snd = _SFX_CACHE.get(nome_sfx)
    if snd:
        try:
            snd.set_volume(_VOLUME)
            snd.play()
        except Exception as e:
            registrar_erro("audio_manager", f"Erro ao reproduzir som '{nome_sfx}': {e}")
    else:
        registrar_aviso("audio_manager", f"Efeito sonoro '{nome_sfx}' não encontrado no cache.")
