"""
core/router.py - Mapeia endpoints definidos no YAML/JSON de spec
Autor: Guilherme Crepaldi
"""

import yaml
import json
from pathlib import Path


def load_spec(spec_path: str) -> list:
    """
    Carrega a spec do arquivo YAML ou JSON.
    Retorna uma lista de endpoints.
    """
    path = Path(spec_path)
    if not path.exists():
        raise FileNotFoundError(f"Spec nao encontrada: {spec_path}")

    conteudo = path.read_text(encoding="utf-8")

    if path.suffix in (".yaml", ".yml"):
        spec = yaml.safe_load(conteudo)
    elif path.suffix == ".json":
        spec = json.loads(conteudo)
    else:
        raise ValueError(f"Formato nao suportado: {path.suffix}")

    # Normaliza pra lista de endpoints
    endpoints = spec.get("endpoints", spec if isinstance(spec, list) else [])

    # Validacao basica
    for ep in endpoints:
        if "method" not in ep:
            ep["method"] = "GET"  # default se nao especificar
        if "path" not in ep:
            # TODO: isso aqui vai quebrar, preciso tratar melhor
            print(f"WARNING: endpoint sem path encontrado: {ep}")
        if "status" not in ep:
            ep["status"] = 200

    # DEBUG: print(f"Carregados {len(endpoints)} endpoints da spec")
    return endpoints


def find_route(endpoints: list, method: str, request_path: str):
    """
    Procura um endpoint que corresponda ao method + path.
    Suporta variaveis de path tipo /users/:id (futuro).
    """
    # Remove trailing slash pra comparacao
    req_path = request_path.rstrip("/") or "/"

    for ep in endpoints:
        ep_path = ep.get("path", "").rstrip("/") or "/"
        ep_method = ep.get("method", "GET").upper()

        if ep_method == method.upper() and ep_path == req_path:
            return ep

        # TODO: suportar parametros de rota tipo /users/:id
        # TODO: suportar query params na rota

    return None
