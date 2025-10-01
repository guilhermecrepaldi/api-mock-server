"""
Configuracoes globais do api-mock-server
Autor: Guilherme Crepaldi
"""

import os
from pathlib import Path

# Diretorio base do projeto
BASE_DIR = Path(__file__).resolve().parent

# Defaults
DEFAULT_PORT = 3000
DEFAULT_HOST = "0.0.0.0"
DEFAULT_DELAY = 0  # ms
DEFAULT_SPEC = BASE_DIR / "samples" / "api_spec.yaml"

# Cache de templates (evita ler arquivo toda requisicao)
TEMPLATE_CACHE_ENABLED = True

# CORS - liberado por enquanto, depois ajusto
CORS_ORIGINS = ["*"]

# Nao esquecer de mudar isso em producao
DEBUG_MODE = True
