# API — Plataforma de Reservas

Documentação interativa gerada automaticamente (OpenAPI):

- Swagger UI: `GET /docs`
- ReDoc: `GET /redoc`
- Esquema: `GET /openapi.json`

Todos os instantes (`start`, `end`, `window_start`, `window_end`) são expressos
em **minutos de época** (minutos inteiros desde 1970-01-01T00:00:00Z).

## Autenticação

O fluxo é OAuth2 *password* com token JWT (Bearer). Endpoints de **escrita**
exigem o cabeçalho `Authorization: Bearer <token>`.

| Método | Rota             | Descrição                                   | Auth |
|--------|------------------|---------------------------------------------|:----:|
| POST   | `/auth/register` | Registrar usuário (`email`, `password`)     |  —   |
| POST   | `/auth/token`    | Login (form `username`/`password`) → token  |  —   |
| GET    | `/auth/me`       | Dados do usuário autenticado                |  ✔   |

## Sistema

| Método | Rota        | Descrição                | Resposta                          |
|--------|-------------|--------------------------|-----------------------------------|
| GET    | `/health`   | Liveness probe           | `{"status": "ok"}`                |
| GET    | `/version`  | Nome e versão do serviço | `{"name": ..., "version": ...}`   |

## Recursos

| Método | Rota                                       | Descrição                            | Auth |
|--------|--------------------------------------------|--------------------------------------|:----:|
| GET    | `/resources`                               | Listar recursos                      |  —   |
| POST   | `/resources`                               | Criar recurso                        |  ✔   |
| GET    | `/resources/{id}`                          | Obter recurso                        |  —   |
| PATCH  | `/resources/{id}`                          | Atualizar recurso (parcial)          |  ✔   |
| DELETE | `/resources/{id}`                          | Remover recurso                      |  ✔   |
| POST   | `/resources/{id}/availability-rules`       | Adicionar janela de disponibilidade  |  ✔   |
| GET    | `/resources/{id}/availability`             | Listar slots livres                  |  —   |

## Reservas

| Método | Rota                              | Descrição                                       | Auth |
|--------|-----------------------------------|-------------------------------------------------|:----:|
| POST   | `/reservations`                   | Criar reserva (anti-overbooking → **409**)      |  ✔   |
| GET    | `/reservations/{id}`              | Obter reserva                                   |  ✔   |
| POST   | `/reservations/{id}/confirm`      | Confirmar reserva pendente                      |  ✔   |
| POST   | `/reservations/{id}/cancel`       | Cancelar (janela mínima; violação → **409**)    |  ✔   |
| POST   | `/reservations/{id}/no-show`      | Marcar no-show (após o início; senão → **422**) |  ✔   |

Estados da reserva: `PENDING`, `CONFIRMED`, `CANCELLED`, `NO_SHOW`.

## Webhooks

| Método | Rota         | Descrição                                  | Auth |
|--------|--------------|--------------------------------------------|:----:|
| POST   | `/webhooks`  | Registrar URL para um `event`              |  ✔   |

Eventos disparados: `reservation.created`, `reservation.confirmed`,
`reservation.cancelled`, `reservation.no_show`. Cada assinatura recebe o payload
serializado; a entrega HTTP real depende de `WEBHOOK_DELIVERY_ENABLED=true`.

## Erros

Erros de negócio retornam JSON consistente:

```json
{"error": {"code": "overbooking", "message": "intervalo indisponível: conflito com reserva existente"}}
```

Códigos: `not_found` (404), `conflict`/`overbooking`/`cancellation_policy`/`invalid_transition`
(409), `validation_error` (422), `authentication_error` (401).
