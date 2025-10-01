# Notas pessoais - api-mock-server

## Ideia original
Precisava de um mock server rapido pra testar um frontend React e nao queria depender de servicos online tipo mockapi.io. Dai pensei: por que nao fazer um baseado em YAML mesmo?

## Decisoes tecnicas
- Usei Flask em vez de FastAPI pq e mais simples e nao precisa de async pra mock
- O catching-all route (/<path:subpath>) foi a saida mais limpa em vez de registrar cada endpoint manualmente
- Waitress como production server, mas fallback pro dev server do Flask
- Template engine caseira com regex em vez de Jinja2 pra evitar dependencia extra (acabei colocando jinja2 no requirements mesmo assim, vai entender)

## Problemas conhecidos
- Nao suporta parametros de rota tipo /users/:id ainda - precisa refatorar o find_route
- O random_uuid e fake, nao segue o padrao UUID real
- Validacao ainda muito basica, so campos obrigatorios e types
- CORS liberado pra qualquer origem (nao usar em producao)

## TODO
- [ ] Suporte a parametros de rota
- [ ] Query params no response builder
- [ ] Logging estruturado em vez de print
- [ ] Cache de specs para nao ler arquivo toda req
- [ ] Modo recording: gravar requests e re-play depois
- [ ] Importar OpenAPI 3.0

## Lembretes
- Commit 1: leitor de spec YAML e roteador de endpoints (01/10)
- Commit 2: response builder com variaveis e templates (10/10)
- Commit 3: servidor HTTP funcional com Flask (18/10)
- Commit 4: docs e samples (28/10)
