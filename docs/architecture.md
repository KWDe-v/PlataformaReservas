# Arquitetura — Plataforma de Reservas

## Visão geral

Plataforma de Reservas implementa o domínio **Booking / Scheduling**. O código
segue princípios de Clean Architecture e SOLID, mantendo o núcleo de domínio
independente de frameworks e infraestrutura. Cada requisição atravessa camadas
bem definidas — API → serviço → repositório → banco — com uma transação por
requisição.

## Camadas

| Camada             | Pacote                    | Responsabilidade                                             |
|--------------------|---------------------------|--------------------------------------------------------------|
| Domínio            | `models/`, `availability` | Entidades ORM e regras puras de disponibilidade/overbooking  |
| Aplicação/Serviços | `services/`               | Casos de uso, orquestração e políticas de negócio            |
| Persistência       | `repositories/`, `db/`    | Acesso a dados isolado (SQLAlchemy async)                     |
| Interface          | `api/`, `schemas/`        | Routers FastAPI e contratos Pydantic v2                      |
| Transversal        | `core/`                   | Segurança (JWT/PBKDF2), dependências e exceções de domínio   |
| Assíncrono         | `worker`, `tasks`         | Confirmações, lembretes e entrega de webhooks (Celery)       |

## Modelos de domínio

- **User** — conta autenticável (e-mail único, senha com hash PBKDF2).
- **Resource** — recurso agendável com `slot_size_minutes` padrão.
- **AvailabilityRule** — janela contígua (em *minutos de época*) em que o recurso
  pode ser reservado.
- **Reservation** — reserva com ciclo de vida `PENDING → CONFIRMED → CANCELLED / NO_SHOW`.
- **WebhookSubscription** — URL inscrita para receber eventos de um tipo.

O tempo é representado uniformemente em **minutos de época** (minutos inteiros
desde 1970-01-01T00:00:00Z), a mesma unidade consumida por
`booking.availability`.

## Regras de negócio

- **Disponibilidade**: `ResourceService.availability` combina cada
  `AvailabilityRule` do recurso com as reservas ativas e reutiliza
  `availability.free_slots`/`conflicts` para enumerar os slots livres.
- **Anti-overbooking**: ao criar uma reserva, o serviço verifica conflito com as
  reservas ativas (`PENDING`/`CONFIRMED`) via `conflicts`; havendo colisão,
  levanta `OverbookingError` → HTTP **409**.
- **Cancelamento**: exige antecedência mínima (`cancellation_window_minutes`);
  dentro da janela, `CancellationPolicyError` → HTTP **409**.
- **No-show**: só pode ser marcado após o início da reserva; caso contrário,
  `ValidationError` → HTTP **422**.
- **Confirmação/lembrete**: enfileirados como tasks Celery
  (`send_confirmation`, `send_reminder`). Em testes rodam em modo *eager*.
- **Webhooks**: `WebhookService.dispatch` serializa o evento e enfileira
  `deliver_webhook` para cada assinatura. A entrega HTTP real só ocorre quando
  `webhook_delivery_enabled=true`; caso contrário o payload é apenas serializado
  e registrado.

## Decisões

- **Configuração**: 12-factor, via variáveis de ambiente (`.env`), tipada.
- **Persistência**: SQLAlchemy 2 async; PostgreSQL (`asyncpg`) em produção,
  SQLite (`aiosqlite`, `StaticPool`) nos testes — sem tocar no código de produção.
- **Autenticação**: JWT (PyJWT, HS256); senhas com PBKDF2-HMAC-SHA256 (stdlib,
  sem dependências binárias). A escrita é protegida por `get_current_user`.
- **Erros**: exceções de domínio explícitas (`core/exceptions.py`) traduzidas por
  um único handler para JSON `{"error": {"code", "message"}}`, sem vazar infra.
- **Observabilidade**: logging estruturado (structlog) com contexto por evento.
- **Tipagem**: `mypy --strict` limpo em todo o código-fonte.

## Fluxo de dados

A camada de interface valida a entrada com modelos Pydantic, resolve as
dependências (sessão, serviços e usuário autenticado), delega ao serviço de
aplicação — que coordena domínio e repositórios — e a transação é confirmada ao
final da requisição. Efeitos assíncronos (confirmações e webhooks) são delegados
ao Celery.
