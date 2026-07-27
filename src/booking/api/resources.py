"""Endpoints de recursos e disponibilidade."""
from __future__ import annotations

from fastapi import APIRouter, status

from booking.core.deps import CurrentUser, ResourceServiceDep
from booking.schemas.resource import (
    AvailabilityRuleCreate,
    AvailabilityRuleRead,
    ResourceCreate,
    ResourceRead,
    ResourceUpdate,
    SlotRead,
)

router = APIRouter(prefix="/resources", tags=["resources"])


@router.get("", response_model=list[ResourceRead])
async def list_resources(service: ResourceServiceDep) -> list[ResourceRead]:
    """Listar todos os recursos."""
    resources = await service.list_all()
    return [ResourceRead.model_validate(r) for r in resources]


@router.post("", response_model=ResourceRead, status_code=status.HTTP_201_CREATED)
async def create_resource(
    data: ResourceCreate, service: ResourceServiceDep, _: CurrentUser
) -> ResourceRead:
    """Criar um recurso (requer autenticação)."""
    resource = await service.create(data)
    return ResourceRead.model_validate(resource)


@router.get("/{resource_id}", response_model=ResourceRead)
async def get_resource(resource_id: int, service: ResourceServiceDep) -> ResourceRead:
    """Obter um recurso pelo identificador."""
    resource = await service.get(resource_id)
    return ResourceRead.model_validate(resource)


@router.patch("/{resource_id}", response_model=ResourceRead)
async def update_resource(
    resource_id: int, data: ResourceUpdate, service: ResourceServiceDep, _: CurrentUser
) -> ResourceRead:
    """Atualizar parcialmente um recurso (requer autenticação)."""
    resource = await service.update(resource_id, data)
    return ResourceRead.model_validate(resource)


@router.delete("/{resource_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_resource(
    resource_id: int, service: ResourceServiceDep, _: CurrentUser
) -> None:
    """Remover um recurso (requer autenticação)."""
    await service.delete(resource_id)


@router.post(
    "/{resource_id}/availability-rules",
    response_model=AvailabilityRuleRead,
    status_code=status.HTTP_201_CREATED,
)
async def add_availability_rule(
    resource_id: int,
    data: AvailabilityRuleCreate,
    service: ResourceServiceDep,
    _: CurrentUser,
) -> AvailabilityRuleRead:
    """Adicionar uma janela de disponibilidade ao recurso (requer autenticação)."""
    rule = await service.add_availability_rule(resource_id, data.window_start, data.window_end)
    return AvailabilityRuleRead.model_validate(rule)


@router.get("/{resource_id}/availability", response_model=list[SlotRead])
async def get_availability(resource_id: int, service: ResourceServiceDep) -> list[SlotRead]:
    """Listar os slots livres do recurso."""
    slots = await service.availability(resource_id)
    return [SlotRead(start=s.start, end=s.end) for s in slots]
