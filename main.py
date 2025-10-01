"""
api-mock-server: Servidor mock de APIs REST a partir de YAML/JSON
Autor: Guilherme Crepaldi

Uso:
    api-mock-server --spec samples/api_spec.yaml --port 3000 --delay 200
"""

import sys
import argparse
from config import DEFAULT_PORT, DEFAULT_HOST, DEFAULT_DELAY, DEFAULT_SPEC
from server import start_server


def parse_args():
    parser = argparse.ArgumentParser(
        description="api-mock-server - Mock REST API server from YAML specs"
    )
    parser.add_argument(
        "--spec",
        type=str,
        default=str(DEFAULT_SPEC),
        help="Caminho do arquivo YAML/JSON de spec",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=DEFAULT_PORT,
        help=f"Porta do servidor (default: {DEFAULT_PORT})",
    )
    parser.add_argument(
        "--host",
        type=str,
        default=DEFAULT_HOST,
        help=f"Host do servidor (default: {DEFAULT_HOST})",
    )
    parser.add_argument(
        "--delay",
        type=int,
        default=DEFAULT_DELAY,
        help="Delay artificial em ms para todas as rotas",
    )
    return parser.parse_args()


def main():
    args = parse_args()

    # TODO: validar se o arquivo existe antes de tentar ler
    # TODO: suportar multiplas specs

    print(f"[api-mock-server] Iniciando com spec: {args.spec}")
    print(f"[api-mock-server] Porta: {args.port} | Delay: {args.delay}ms")

    start_server(
        spec_path=args.spec,
        host=args.host,
        port=args.port,
        global_delay=args.delay,
    )


if __name__ == "__main__":
    main()
