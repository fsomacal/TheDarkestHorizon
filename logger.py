import logging
import os

ARQUIVO_LOG_PADRAO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "error.log")

_LOGGER_CONFIGURADO = False


def configurar_logger(caminho_log=ARQUIVO_LOG_PADRAO):
    global _LOGGER_CONFIGURADO
    logger = logging.getLogger("thedarkesthorizon")
    logger.setLevel(logging.INFO)

    if not _LOGGER_CONFIGURADO:
        pasta = os.path.dirname(caminho_log)
        if pasta and not os.path.exists(pasta):
            os.makedirs(pasta, exist_ok=True)

        handler = logging.FileHandler(caminho_log, encoding="utf-8")
        handler.setLevel(logging.INFO)
        formatter = logging.Formatter(
            "%(asctime)s [%(levelname)s] %(name)s: %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        logger.propagate = False
        _LOGGER_CONFIGURADO = True

    return logger


def reconfigurar_arquivo_log(caminho_log):
    global _LOGGER_CONFIGURADO
    logger = logging.getLogger("thedarkesthorizon")
    for h in list(logger.handlers):
        h.close()
        logger.removeHandler(h)
    _LOGGER_CONFIGURADO = False
    return configurar_logger(caminho_log)


def get_logger(submodulo=None):
    base = configurar_logger()
    if submodulo:
        return base.getChild(submodulo)
    return base


def registrar_info(modulo, mensagem):
    get_logger(modulo).info(mensagem)


def registrar_aviso(modulo, mensagem):
    get_logger(modulo).warning(mensagem)


def registrar_erro(modulo, mensagem, exc_info=False):
    get_logger(modulo).error(mensagem, exc_info=exc_info)


def registrar_excecao(modulo, mensagem):
    get_logger(modulo).exception(mensagem)
