from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session
from template_matching_api.api.dependencies import get_session
from template_matching_api.api_models.workspace import (
    WorkspaceIn,
    WorkspaceOut,
    WorkspaceUpdate
)
from template_matching_api.db_model import Workspace

router = APIRouter()


@router.get("/", status_code=status.HTTP_200_OK)
def list_workspaces(
        session: Session = Depends(get_session)
) -> list[WorkspaceOut]:
    rows = session.scalars(select(Workspace)).all()
    return [WorkspaceOut.model_validate(w) for w in rows]


@router.get("/{workspace_id}", status_code=status.HTTP_200_OK)
def get_workspace(
        workspace_id: int,
        session: Session = Depends(get_session)
) -> WorkspaceOut:
    w = session.scalar(select(Workspace).where(Workspace.id == workspace_id))
    if not w:
        raise HTTPException(status_code=404, detail="Workspace not found")
    return WorkspaceOut.model_validate(w)


@router.post("/", status_code=status.HTTP_201_CREATED)
def create_workspace(
        body: WorkspaceIn,
        session: Session = Depends(get_session)
) -> WorkspaceOut:
    w = Workspace(
        name=body.name,
        data_spec=body.data_spec.model_dump(mode="json")
    )
    session.add(w)
    session.flush()
    session.refresh(w)
    return WorkspaceOut.model_validate(w)


@router.patch("/{workspace_id}", status_code=status.HTTP_204_NO_CONTENT)
def update_workspace(
        workspace_id: int,
        body: WorkspaceUpdate,
        session: Session = Depends(get_session)
) -> None:
    w = session.scalar(select(Workspace).where(Workspace.id == workspace_id))
    if not w:
        raise HTTPException(status_code=404, detail="Workspace not found")
    if body.name is not None:
        w.name = body.name
    if body.data_spec is not None:
        w.data_spec = body.data_spec.model_dump(mode="json")


@router.delete("/{workspace_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_workspace(
        workspace_id: int,
        session: Session = Depends(get_session)
) -> None:
    w = session.scalar(select(Workspace).where(Workspace.id == workspace_id))
    if not w:
        raise HTTPException(status_code=404, detail="Workspace not found")
    session.delete(w)
    session.commit()
