"""
core/response_builder.py - Constroi respostas com templates e variaveis
Autor: Guilherme Crepaldi
"""

import json
import re
import random
from datetime import datetime


# Padrao pra encontrar variaveis no template: {{nome_variavel}}
VAR_PATTERN = re.compile(r"\{\{(\w+)\}\}")


def build_response(endpoint: dict, request_data: dict = None) -> tuple:
    """
    Constroi a resposta baseada no endpoint configurado.
    Suporta templates com variaveis, headers customizados, etc.

    Retorna: (status_code, headers, body)
    """
    status = endpoint.get("status", 200)
    headers = endpoint.get("headers", {"Content-Type": "application/json"})
    body_template = endpoint.get("body", {})

    # Se body_template for string, tenta parsear como JSON
    if isinstance(body_template, str):
        try:
            body_template = json.loads(body_template)
        except json.JSONDecodeError:
            pass

    # Processa variaveis no body
    body_resolvido = _resolve_vars(body_template, request_data)

    return status, headers, body_resolvido


def _resolve_vars(obj, request_data: dict = None):
    """
    Resolve {{variaveis}} recursivamente em dicts, lists e strings.
    """
    if request_data is None:
        request_data = {}

    if isinstance(obj, dict):
        return {k: _resolve_vars(v, request_data) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [_resolve_vars(item, request_data) for item in obj]
    elif isinstance(obj, str):
        return _resolve_string(obj, request_data)
    else:
        return obj


def _resolve_string(template: str, request_data: dict) -> str:
    """
    Substitui {{variaveis}} na string template.
    Variaveis especiais sao geradas dinamicamente.
    """
    def _replace(match):
        var_name = match.group(1)

        # Variaveis pre-definidas
        if var_name == "now":
            return datetime.now().isoformat()
        elif var_name == "timestamp":
            return str(int(datetime.now().timestamp()))
        elif var_name == "random_int":
            return str(random.randint(1, 999999))
        elif var_name == "random_uuid":
            # UUID fake pra nao ter dependencia
            return f"{random.randint(10000000,99999999)}-{random.randint(1000,9999)}-{random.randint(1000,9999)}-{random.randint(1000,9999)}-{random.randint(100000000000,999999999999)}"
        elif var_name == "random_name":
            nomes = ["Joao", "Maria", "Pedro", "Ana", "Carlos", "Lucia"]
            return random.choice(nomes)

        # Tenta pegar do request_data
        if var_name in request_data:
            return str(request_data[var_name])

        # TODO: logar warning quando variavel nao encontrada
        return f"{{{{{var_name}}}}}"

    return VAR_PATTERN.sub(_replace, template)
