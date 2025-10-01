"""
Testes para o api-mock-server
Autor: Guilherme Crepaldi
"""

import pytest
import json
import sys
import os

# Adiciona o diretorio raiz ao path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from core.router import load_spec, find_route
from core.response_builder import build_response
from core.validator import validate_request, try_parse_body
from core.delay_simulator import parse_delay_config


SAMPLE_SPEC = os.path.join(os.path.dirname(__file__), "..", "samples", "api_spec.yaml")


class TestRouter:
    def test_load_spec_returns_list(self):
        endpoints = load_spec(SAMPLE_SPEC)
        assert isinstance(endpoints, list)
        assert len(endpoints) > 0

    def test_find_route_exact_match(self):
        endpoints = load_spec(SAMPLE_SPEC)
        ep = find_route(endpoints, "GET", "/health")
        assert ep is not None
        assert ep["path"] == "/health"

    def test_find_route_not_found(self):
        endpoints = load_spec(SAMPLE_SPEC)
        ep = find_route(endpoints, "GET", "/nao-existe")
        assert ep is None

    def test_find_route_wrong_method(self):
        endpoints = load_spec(SAMPLE_SPEC)
        ep = find_route(endpoints, "DELETE", "/health")
        assert ep is None


class TestResponseBuilder:
    def test_basic_response(self):
        endpoint = {
            "status": 200,
            "headers": {"Content-Type": "application/json"},
            "body": {"mensagem": "ok"}
        }
        status, headers, body = build_response(endpoint)
        assert status == 200
        assert body["mensagem"] == "ok"

    def test_template_variables(self):
        endpoint = {
            "status": 200,
            "body": {"now": "{{now}}", "timestamp": "{{timestamp}}"}
        }
        status, headers, body = build_response(endpoint)
        assert "{{now}}" not in str(body)
        assert "{{timestamp}}" not in str(body)

    def test_request_data_in_template(self):
        endpoint = {
            "status": 200,
            "body": {"echo": "{{mensagem}}"}
        }
        status, headers, body = build_response(endpoint, {"mensagem": "teste123"})
        assert body["echo"] == "teste123"


class TestValidator:
    def test_validate_required_fields_pass(self):
        endpoint = {
            "validation": {
                "required": ["nome", "email"]
            }
        }
        body = {"nome": "Joao", "email": "joao@teste.com"}
        valido, erro = validate_request(endpoint, body)
        assert valido is True

    def test_validate_missing_field(self):
        endpoint = {
            "validation": {
                "required": ["nome", "email"]
            }
        }
        body = {"nome": "Joao"}
        valido, erro = validate_request(endpoint, body)
        assert valido is False
        assert "email" in erro

    def test_validate_type_mismatch(self):
        endpoint = {
            "validation": {
                "required": ["quantidade"],
                "types": {"quantidade": "number"}
            }
        }
        body = {"quantidade": "nao_eh_numero"}
        valido, erro = validate_request(endpoint, body)
        assert valido is False

    def test_parse_body_json(self):
        raw = b'{"nome": "teste"}'
        parsed = try_parse_body(raw)
        assert parsed["nome"] == "teste"

    def test_parse_body_invalid(self):
        raw = b'nao eh json'
        parsed = try_parse_body(raw)
        assert parsed == {}


class TestDelayConfig:
    def test_endpoint_delay_overrides_global(self):
        endpoint = {"delay": 300}
        min_d, max_d = parse_delay_config(endpoint, 100)
        assert min_d == 300

    def test_global_delay_fallback(self):
        endpoint = {}
        min_d, max_d = parse_delay_config(endpoint, 500)
        assert min_d == 500

    def test_delay_range(self):
        endpoint = {"delay": {"min": 100, "max": 500}}
        min_d, max_d = parse_delay_config(endpoint)
        assert min_d == 100
        assert max_d == 500

    def test_no_delay(self):
        endpoint = {}
        min_d, max_d = parse_delay_config(endpoint, 0)
        assert min_d == 0
        assert max_d is None
