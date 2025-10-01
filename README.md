# api-mock-server

A lightweight REST API mock server driven by YAML/JSON configuration files.  
Ideal for frontend development, integration testing, and API prototyping without a real backend.

## Features

- **YAML/JSON Specs** — Define endpoints, responses, headers, and status codes in a single config file
- **Dynamic Variables** — Templates with `{{now}}`, `{{random_int}}`, `{{random_uuid}}`, and request-body injection
- **Configurable Latency** — Simulate real-world network delays per-endpoint or globally
- **CORS Enabled** — Ready to use from any browser-based frontend
- **Request Validation** — Basic required-fields and type checking for POST/PUT/PATCH endpoints
- **Multiple Specs** — Load different specs for different environments

## Installation

```bash
pip install -r requirements.txt
```

## Usage

### Quick Start

```bash
python main.py --spec samples/api_spec.yaml --port 3000
```

### Available Options

| Flag | Default | Description |
|------|---------|-------------|
| `--spec` | `samples/api_spec.yaml` | Path to YAML/JSON spec file |
| `--port` | `3000` | Server port |
| `--host` | `0.0.0.0` | Server host |
| `--delay` | `0` | Global artificial delay in ms |

### Testing Endpoints

```bash
# Health check
curl http://localhost:3000/health

# List users
curl http://localhost:3000/users

# Create user (with validation)
curl -X POST http://localhost:3000/users \
  -H "Content-Type: application/json" \
  -d '{"nome": "Jane Doe", "email": "jane@example.com"}'

# List products (with 100ms delay)
curl http://localhost:3000/products

# Auth login
curl -X POST http://localhost:3000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "secret"}'
```

## Spec Format

Each spec file contains a list of `endpoints`. Each endpoint has:

```yaml
- method: GET | POST | PUT | DELETE | PATCH
  path: /your-route
  status: 200
  delay: 150                    # optional: ms delay
  headers:
    Content-Type: application/json
  body:
    key: "{{dynamic_var}}"
  validation:
    required:
      - field_name
    types:
      field_name: string
```

### Built-in Template Variables

| Variable | Description |
|----------|-------------|
| `{{now}}` | Current ISO timestamp |
| `{{timestamp}}` | Unix timestamp |
| `{{random_int}}` | Random 6-digit integer |
| `{{random_uuid}}` | Fake UUID |
| `{{random_name}}` | Random Brazilian name |
| `{{variable}}` | Value from request body (POST/PUT) |

## Sample Specs

- `samples/api_spec.yaml` — 5 endpoints (health, users, products, auth, orders)
- `samples/api_spec_custom.yaml` — Status code variations and echo endpoint

## Project Structure

```
api-mock-server/
├── main.py                 # CLI entry point
├── config.py               # Global configuration
├── server.py               # Flask HTTP server
├── core/
│   ├── router.py           # YAML parsing & route matching
│   ├── response_builder.py # Template engine & response assembly
│   ├── delay_simulator.py  # Latency simulation
│   └── validator.py        # Request body validation
├── samples/
│   ├── api_spec.yaml
│   └── api_spec_custom.yaml
└── tests/
    └── test_mock_server.py
```

## Tests

```bash
pytest tests/ -v
```

## Roadmap

- [ ] Parameterized routes (`/users/:id`)
- [ ] Query parameter support
- [ ] Response recording/replay
- [ ] Webhook simulation
- [ ] OpenAPI/Swagger import

## License

MIT
