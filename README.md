        # Plataforma de Reservas

        > Reservas de recursos com disponibilidade e confirmação assíncrona.

        ![python](https://img.shields.io/badge/python-3.12+-3776AB?logo=python&logoColor=white)
        ![license](https://img.shields.io/badge/license-MIT-green)
        ![style](https://img.shields.io/badge/lint-ruff-000000)
        ![types](https://img.shields.io/badge/typing-mypy%20strict-blue)

        Projeto **11** de um portfólio de 20 sistemas Python independentes de nível
        avançado. Domínio: **Booking / Scheduling**. Cada repositório é autossuficiente, tipado,
        testado e pronto para container.

        ## Funcionalidades

        - Recursos, disponibilidade e slots
- Reservas com prevenção de overbooking
- Confirmações/lembretes via Celery + RabbitMQ
- Políticas de cancelamento e no-show
- Calendário e webhooks

        ## Stack

        FastAPI · SQLAlchemy (async) · PostgreSQL · Celery · RabbitMQ · structlog

        ## Arquitetura

        Arquitetura em camadas com separação estrita de responsabilidades (SOLID),
        configuração 12-factor via variáveis de ambiente e logging estruturado.
        Detalhes em [`docs/architecture.md`](docs/architecture.md).

        ```
        Projeto11_PlataformaReservas/
        ├── src/booking/          # código-fonte da aplicação
        ├── tests/                # testes automatizados (pytest)
        ├── docs/                 # arquitetura, instalação e API
        ├── .github/workflows/    # pipeline de CI (lint + mypy + testes)
        ├── Dockerfile            # imagem de produção multi-stage
        ├── docker-compose.yml    # orquestração de serviços
├── pyproject.toml        # dependências e ferramentas
        └── .env.example          # variáveis de ambiente
        ```

        ## Instalação

        Requisitos: Python 3.12+. Passo a passo detalhado em
        [`docs/installation.md`](docs/installation.md).

        ```bash
        python -m venv .venv
        source .venv/bin/activate            # Windows: .venv\Scripts\activate
        pip install -e ".[dev]"
        cp .env.example .env
        ```

        ## Execução

        ```bash
        uvicorn booking.main:app --reload
        ```

        ### Docker

        ```bash
        docker compose up --build
        ```

## API

Com o servidor no ar, a documentação interativa fica em:

- Swagger UI: `http://localhost:8000/docs`
- OpenAPI JSON: `http://localhost:8000/openapi.json`
- Health check: `GET /health` · Versão: `GET /version`

Endpoints de domínio (todos com contratos Pydantic e tratamento de erros):

- `POST /auth/register`, `POST /auth/token`, `GET /auth/me` — autenticação JWT.
- `/resources` — CRUD de recursos, regras de disponibilidade e
  `GET /resources/{id}/availability` (slots livres).
- `/reservations` — criação com **anti-overbooking (409)**, confirmação,
  cancelamento com política de janela mínima e marcação de no-show.
- `POST /webhooks` — registro de URLs para eventos de reserva.

A escrita exige `Authorization: Bearer <token>`. Consulte
[`docs/api.md`](docs/api.md) para o contrato completo.

        ## Testes & Qualidade

        ```bash
        pytest              # suíte de testes
        ruff check src tests
        mypy src
        ```

        Toda mudança passa por CI (GitHub Actions): lint (ruff), tipagem estática
        (mypy strict) e testes com cobertura.

        ## Licença

        Distribuído sob a licença MIT. Veja [`LICENSE`](LICENSE).

        ---

        Autor: **Kleber Ferreira** · 2026
