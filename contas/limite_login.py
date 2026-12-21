from hashlib import sha256
from math import ceil

from django.core.cache import cache
from django.utils import timezone

from .regras import DURACAO_BLOQUEIO_LOGIN, avaliar_tentativas_login


def ip_cliente(meta):
    encaminhados = meta.get("HTTP_X_FORWARDED_FOR", "")
    if encaminhados:
        primeiro = encaminhados.split(",", 1)[0].strip()
        if primeiro:
            return primeiro
    return meta.get("REMOTE_ADDR", "")


def chave_tentativas_login(usuario, meta):
    identidade = f"{usuario.strip().casefold()}\0{ip_cliente(meta)}"
    identificador = sha256(identidade.encode("utf-8")).hexdigest()
    return f"contas:login:{identificador}"


def tentativas_bloqueadas(chave):
    bloqueadas, _ = avaliar_tentativas_login(cache.get(chave, 0), timezone.now())
    return bloqueadas


def registrar_falha_login(chave):
    agora = timezone.now()
    duracao = int(DURACAO_BLOQUEIO_LOGIN.total_seconds())
    if cache.add(chave, 1, timeout=duracao):
        falhas = 1
    else:
        try:
            falhas = cache.incr(chave)
        except ValueError:
            if cache.add(chave, 1, timeout=duracao):
                falhas = 1
            else:
                falhas = cache.incr(chave)

    bloqueadas, expira_em = avaliar_tentativas_login(falhas, agora)
    timeout = max(1, ceil((expira_em - agora).total_seconds()))
    if bloqueadas:
        cache.set(chave, falhas, timeout=timeout)
    elif not cache.touch(chave, timeout=timeout):
        cache.set(chave, falhas, timeout=timeout)
    return bloqueadas


def limpar_tentativas_login(chave):
    cache.delete(chave)
