"""
core/validator.py - Validacao basica de request body
Autor: Guilherme Crepaldi
"""

import json


# TODO: implementar validacao mais robusta com jsonschema
# Por enquanto so verifica se campos obrigatorios existem


def validate_request(endpoint: dict, request_body: dict) -> tuple:
    """
    Valida o request body contra a spec do endpoint.
    Retorna (valido: bool, erro: str)
    """
    validation = endpoint.get("validation", {})

    if not validation:
        return True, ""

    required_fields = validation.get("required", [])

    for field in required_fields:
        if field not in request_body:
            return False, f"Campo obrigatorio ausente: {field}"

    # Validacao de tipos (basica)
    type_map = validation.get("types", {})
    for field, expected_type in type_map.items():
        if field in request_body:
            valor = request_body[field]
            if expected_type == "string" and not isinstance(valor, str):
                return False, f"Campo {field} deve ser string, recebeu {type(valor).__name__}"
            elif expected_type == "number" and not isinstance(valor, (int, float)):
                return False, f"Campo {field} deve ser number, recebeu {type(valor).__name__}"
            elif expected_type == "boolean" and not isinstance(valor, bool):
                return False, f"Campo {field} deve ser boolean, recebeu {type(valor).__name__}"

    return True, ""


def try_parse_body(request_body: bytes) -> dict:
    """
    Tenta fazer parse do body como JSON.
    Retorna dict vazio se falhar.
    """
    if not request_body:
        return {}

    try:
        corpo = json.loads(request_body.decode("utf-8"))
        if isinstance(corpo, dict):
            return corpo
        return {}
    except (json.JSONDecodeError, UnicodeDecodeError):
        # print(f"DEBUG: Erro parseando body: {e}")
        return {}
