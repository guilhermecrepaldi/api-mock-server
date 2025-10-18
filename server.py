"""
server.py - Servidor HTTP Flask que atende requests mockados
Autor: Guilherme Crepaldi
"""

import json
import sys
from flask import Flask, request, jsonify, Response
from core.router import load_spec, find_route
from core.response_builder import build_response
from core.delay_simulator import apply_delay, parse_delay_config
from core.validator import validate_request, try_parse_body
from config import CORS_ORIGINS, DEBUG_MODE


class MockServer:
    """
    Wrapper pro Flask app que gerencia as rotas mockadas.
    """

    def __init__(self, spec_path: str, global_delay: int = 0):
        self.app = Flask(__name__)
        self.spec_path = spec_path
        self.global_delay = global_delay
        self.endpoints = load_spec(spec_path)
        self._register_routes()
        self._register_cors()
        self._register_dashboard()

        print(f"[MockServer] {len(self.endpoints)} endpoints carregados")

    def _register_cors(self):
        """Registra headers CORS em toda resposta."""

        @self.app.after_request
        def add_cors(response):
            response.headers["Access-Control-Allow-Origin"] = ", ".join(CORS_ORIGINS)
            response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, PATCH, OPTIONS"
            response.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization, X-Requested-With"
            return response

    def _register_dashboard(self):
        """Registra uma rota /__admin pra ver status do mock server."""

        @self.app.route("/__admin", methods=["GET"])
        def admin_dashboard():
            total_ep = len(self.endpoints)
            methods = {}
            for ep in self.endpoints:
                m = ep.get("method", "GET").upper()
                methods[m] = methods.get(m, 0) + 1

            return jsonify({
                "server": "api-mock-server",
                "version": "1.0.0",
                "spec": self.spec_path,
                "global_delay_ms": self.global_delay,
                "endpoints_count": total_ep,
                "endpoints_by_method": methods,
                "endpoints": [
                    {"method": ep.get("method", "GET"), "path": ep.get("path"), "status": ep.get("status")}
                    for ep in self.endpoints
                ]
            })

    def _register_routes(self):
        """
        Registra uma rota catching-all que roteia pra configuracao correta.
        Isso evita ter que registrar cada endpoint individualmente no Flask.
        """

        @self.app.route("/<path:subpath>", methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"])
        def catch_all(subpath):
            return self._handle_request(request.method, f"/{subpath}")

        @self.app.route("/", methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"])
        def root():
            return self._handle_request(request.method, "/")

    def reload_spec(self, spec_path: str = None):
        """Recarrega a spec sem reiniciar o servidor."""
        path = spec_path or self.spec_path
        print(f"[MockServer] Recarregando spec: {path}")
        self.endpoints = load_spec(path)
        self.spec_path = path
        print(f"[MockServer] {len(self.endpoints)} endpoints carregados apos reload")

    def _handle_request(self, method: str, path: str):
        """
        Processa uma requisicao: encontra rota, valida, aplica delay, retorna resposta.
        """
        # Trata OPTIONS (preflight) - sempre 200
        if method == "OPTIONS":
            return Response(status=200)

        endpoint = find_route(self.endpoints, method, path)

        if endpoint is None:
            return jsonify({
                "error": "Rota nao encontrada",
                "method": method,
                "path": path
            }), 404

        # DEBUG: print(f"Rota encontrada: {endpoint.get('path')}")

        # Aplica delay (se configurado)
        min_delay, max_delay = parse_delay_config(endpoint, self.global_delay)
        apply_delay(min_delay, max_delay)

        # Valida body se for POST/PUT/PATCH
        if method in ("POST", "PUT", "PATCH"):
            body = try_parse_body(request.data)
            valido, erro = validate_request(endpoint, body)
            if not valido:
                return jsonify({"error": erro, "status": "validation_failed"}), 400
        else:
            body = {}

        # Constroi resposta
        # TODO: passar query params pra response builder
        status, headers, response_body = build_response(endpoint, body)

        # Converte response_body pra JSON se for dict
        if isinstance(response_body, dict) or isinstance(response_body, list):
            resp = jsonify(response_body)
            resp.status_code = status
            for k, v in headers.items():
                resp.headers[k] = v
            return resp

        return Response(
            response=str(response_body),
            status=status,
            headers=headers,
        )


def start_server(spec_path: str, host: str, port: int, global_delay: int = 0):
    """Inicia o servidor Flask."""
    server = MockServer(spec_path, global_delay)
    # Usando waitress em vez do dev server do Flask pra algo mais real
    try:
        from waitress import serve
        print(f"[api-mock-server] Servidor rodando em http://{host}:{port}")
        print(f"[api-mock-server] Admin: http://{host}:{port}/__admin")
        serve(server.app, host=host, port=port)
    except ImportError:
        print("[api-mock-server] waitress nao disponivel, usando dev server do Flask")
        server.app.run(host=host, port=port, debug=DEBUG_MODE)


if __name__ == "__main__":
    # Teste rapido: python server.py --port 4000
    # TODO: melhorar isso
    port = 3000
    spec = "samples/api_spec.yaml"
    if len(sys.argv) > 1:
        for i, arg in enumerate(sys.argv):
            if arg == "--port" and i + 1 < len(sys.argv):
                port = int(sys.argv[i + 1])
            if arg == "--spec" and i + 1 < len(sys.argv):
                spec = sys.argv[i + 1]
    start_server(spec, "0.0.0.0", port, 0)
