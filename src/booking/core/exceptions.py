"""Exceções de domínio da Plataforma de Reservas.

Cada exceção carrega o código HTTP adequado. Um único handler em
:mod:`booking.main` traduz qualquer :class:`DomainError` para uma resposta JSON
consistente, evitando o vazamento de detalhes de infraestrutura.
"""
from __future__ import annotations


class DomainError(Exception):
    """Erro de negócio traduzível para uma resposta HTTP.

    Attributes:
        status_code: código HTTP correspondente ao erro.
        code: identificador estável do erro para clientes de API.
    """

    status_code: int = 400
    code: str = "domain_error"

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class NotFoundError(DomainError):
    """Recurso solicitado não existe."""

    status_code = 404
    code = "not_found"


class ConflictError(DomainError):
    """Estado atual impede a operação (ex.: e-mail já cadastrado)."""

    status_code = 409
    code = "conflict"


class OverbookingError(ConflictError):
    """O intervalo pedido colide com uma reserva ativa existente."""

    code = "overbooking"


class CancellationPolicyError(ConflictError):
    """Cancelamento viola a janela mínima de antecedência."""

    code = "cancellation_policy"


class InvalidTransitionError(ConflictError):
    """Transição de estado inválida para a reserva."""

    code = "invalid_transition"


class ValidationError(DomainError):
    """Dados de entrada inconsistentes segundo as regras de negócio."""

    status_code = 422
    code = "validation_error"


class AuthenticationError(DomainError):
    """Credenciais ausentes ou inválidas."""

    status_code = 401
    code = "authentication_error"
