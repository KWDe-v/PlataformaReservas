"""Schemas de recursos, regras de disponibilidade e slots."""
from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, model_validator


class AvailabilityRuleCreate(BaseModel):
    """Janela de disponibilidade a ser adicionada a um recurso."""

    window_start: int = Field(ge=0, description="Início da janela em minutos de época.")
    window_end: int = Field(gt=0, description="Fim da janela em minutos de época.")

    @model_validator(mode="after")
    def _check_order(self) -> AvailabilityRuleCreate:
        if self.window_end <= self.window_start:
            raise ValueError("window_end deve ser maior que window_start")
        return self


class AvailabilityRuleRead(BaseModel):
    """Regra de disponibilidade persistida."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    resource_id: int
    window_start: int
    window_end: int


class ResourceCreate(BaseModel):
    """Dados para criar um recurso."""

    name: str = Field(min_length=1, max_length=120)
    description: str = Field(default="", max_length=500)
    slot_size_minutes: int = Field(default=60, gt=0, le=1440)


class ResourceUpdate(BaseModel):
    """Campos alteráveis de um recurso (todos opcionais)."""

    name: str | None = Field(default=None, min_length=1, max_length=120)
    description: str | None = Field(default=None, max_length=500)
    slot_size_minutes: int | None = Field(default=None, gt=0, le=1440)


class ResourceRead(BaseModel):
    """Representação de um recurso."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str
    slot_size_minutes: int
    created_at: datetime


class SlotRead(BaseModel):
    """Slot livre calculado para um recurso."""

    start: int
    end: int
