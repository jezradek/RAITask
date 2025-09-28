from __future__ import annotations
from typing import Optional
from pydantic import BaseModel, ConfigDict

from .data_specification import DataSpecification


class WorkspaceBase(BaseModel):
    name: str
    data_spec: DataSpecification


class WorkspaceIn(WorkspaceBase):
    pass


class WorkspaceOut(WorkspaceBase):
    model_config = ConfigDict(from_attributes=True)
    id: int


class WorkspaceUpdate(BaseModel):
    name: Optional[str] = None
    data_spec: Optional[DataSpecification] = None
