"""Limitador de tentativas em memória (por chave). Reinicia com o processo."""
import time
from collections import defaultdict, deque
from typing import Callable

MAX_CHAVES = 10_000


class RateLimiter:
    def __init__(self, max_falhas: int = 5, janela_s: int = 600, relogio: Callable[[], float] = time.monotonic):
        self.max_falhas = max_falhas
        self.janela_s = janela_s
        self._relogio = relogio
        self._falhas: dict[str, deque] = defaultdict(deque)

    def _limpar(self, chave: str) -> deque:
        agora = self._relogio()
        fila = self._falhas[chave]
        while fila and agora - fila[0] > self.janela_s:
            fila.popleft()
        return fila

    def bloqueado(self, chave: str) -> bool:
        return len(self._limpar(chave)) >= self.max_falhas

    def registrar_falha(self, chave: str) -> None:
        if len(self._falhas) >= MAX_CHAVES and chave not in self._falhas:
            self._falhas.clear()
        self._limpar(chave).append(self._relogio())

    def limpar(self, chave: str) -> None:
        self._falhas.pop(chave, None)

    def reset(self) -> None:
        self._falhas.clear()


login_limiter = RateLimiter()
