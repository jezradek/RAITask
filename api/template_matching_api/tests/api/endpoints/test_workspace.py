import pytest
from starlette.testclient import TestClient
from sqlalchemy.orm import Session
from sqlalchemy import select

from template_matching_api.db_model import Workspace
from template_matching_api.api_models.workspace import WorkspaceOut


# --- fixtures ---------------------------------------------------------------

@pytest.fixture
def with_workspaces(session: Session) -> list[Workspace]:
    rows: list[Workspace] = []
    for i in range(3):
        ws = Workspace(
            name=f"ws-{i}",
            data_spec={"file_type": "PDF" if i % 2 == 0 else "IMAGE"}
        )
        rows.append(ws)
    session.add_all(rows)
    session.commit()
    return rows


# --- tests ------------------------------------------------------------------

def test_list_workspaces(
        with_workspaces: list[Workspace],
        client: TestClient
) -> None:
    resp = client.get("/api/workspace/")
    assert resp.status_code == 200

    body = resp.json()
    assert body == [
        WorkspaceOut.model_validate(ws).model_dump(mode="json")
        for ws in with_workspaces
    ]


def test_create_workspace_ok(
        client: TestClient,
        session: Session
) -> None:
    payload = {
        "name": "finance-q3",
        "data_spec": {"file_type": "PDF", "date_from": "2024-01-01"}
    }
    resp = client.post("/api/workspace/", json=payload)
    assert resp.status_code == 201, resp.text

    data = resp.json()
    assert data["id"] > 0
    assert data["name"] == "finance-q3"

    # integration side-effect: persisted
    ws = session.get(Workspace, data["id"])
    assert ws is not None
    assert ws.name == "finance-q3"
    assert ws.data_spec["file_type"] == "PDF"
    assert ws.data_spec["date_from"] == "2024-01-01"


@pytest.mark.parametrize(
    "bad_payload",
    [
        # invalid file_type
        {"name": "x", "data_spec": {"file_type": "TXT"}},
        # date_from > date_to
        {"name": "x", "data_spec": {"date_from": "2024-02-10", "date_to": "2024-01-01"}},
        # future dates (way in the future)
        {"name": "x", "data_spec": {"date_from": "2999-01-01"}},
        {"name": "x", "data_spec": {"date_to": "2999-01-01"}},
        # none of the fields provided
        {"name": "x", "data_spec": {}},
    ],
)
def test_create_workspace_validation_errors(
        client: TestClient,
        bad_payload: dict
) -> None:
    resp = client.post("/api/workspace/", json=bad_payload)
    assert resp.status_code in (400, 422), resp.text


def test_get_workspace(
        with_workspaces: list[Workspace],
        client: TestClient
) -> None:
    for ws in with_workspaces:
        resp = client.get(f"/api/workspace/{ws.id}")
        assert resp.status_code == 200
        assert resp.json() == WorkspaceOut.model_validate(ws).model_dump(mode="json")


def test_update_workspace_name_and_spec(
    with_workspaces: list[Workspace],
        client: TestClient,
        session: Session
) -> None:
    ws = with_workspaces[0]
    payload = {
        "name": "renamed",
        "data_spec": {
            "file_type": "IMAGE",
            "date_to": "2024-12-31",
        },
    }
    resp = client.patch(
        f"/api/workspace/{ws.id}",
        json=payload,
    )
    assert resp.status_code == 204, resp.text

    # verify in DB
    session.refresh(ws)
    assert ws is not None
    assert ws.name == "renamed"
    assert ws.data_spec.get("file_type") == "IMAGE"
    assert ws.data_spec.get("date_to") == "2024-12-31"


def test_delete_workspace(
    with_workspaces: list[Workspace],
        client: TestClient,
        session: Session
) -> None:
    for ws in with_workspaces:
        ws_id = ws.id
        resp = client.delete(f"/api/workspace/{ws_id}")
        assert resp.status_code == 204

        gone = session.scalar(select(Workspace).where(Workspace.id == ws_id))
        assert gone is None
