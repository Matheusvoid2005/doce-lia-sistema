from datetime import timedelta

LIMITE_TENTATIVAS_LOGIN = 5
DURACAO_BLOQUEIO_LOGIN = timedelta(minutes=15)


def avaliar_tentativas_login(falhas, agora):
    """Informa se a conta/IP está bloqueada e quando a janela expira."""
    return falhas >= LIMITE_TENTATIVAS_LOGIN, agora + DURACAO_BLOQUEIO_LOGIN
