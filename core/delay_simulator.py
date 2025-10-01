"""
core/delay_simulator.py - Simula latencia de rede
Autor: Guilherme Crepaldi
"""

import time
import random


def apply_delay(min_ms: int = 0, max_ms: int = None):
    """
    Aplica um delay artificial antes de responder.
    Se so min_ms for passado, delay fixo.
    Se max_ms tambem for passado, delay aleatorio entre min e max.
    """
    if min_ms == 0 and max_ms is None:
        return

    if max_ms is not None and max_ms > min_ms:
        delay = random.randint(min_ms, max_ms)
    else:
        delay = min_ms

    # DEBUG: print(f"[delay] Esperando {delay}ms...")
    time.sleep(delay / 1000.0)


def parse_delay_config(endpoint: dict, global_delay: int = 0) -> tuple:
    """
    Retorna (min_delay, max_delay) baseado na config do endpoint + global.
    Ordem de precedencia: endpoint > global.
    """
    ep_delay = endpoint.get("delay", None)

    if ep_delay is not None:
        if isinstance(ep_delay, dict):
            return (ep_delay.get("min", 0), ep_delay.get("max", 0))
        return (ep_delay, ep_delay)

    # Delay global se nada no endpoint
    if global_delay > 0:
        return (global_delay, global_delay)

    return (0, None)
