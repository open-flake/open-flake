"""Router-level checks for the ServiceNow-style timestamp format on /api/flake/table.

The EDA `records` source parses `sys_updated_on` as `%Y-%m-%d %H:%M:%S`, so the flake
table router must emit that format while other callers of the table service (the v1 UI
API) keep ISO-8601. The switch is a ContextVar set by an async router dependency.
"""

from datetime import UTC, datetime
from unittest.mock import patch

import pytest
from app.api.flake.table import router
from app.auth.deps import AuthContext, authenticate_request
from app.db import get_db
from app.domain.table_service import _model_to_dict
from app.models import Incident
from fastapi import FastAPI
from fastapi.testclient import TestClient

UPDATED = datetime(2026, 12, 9, 14, 3, 22, 123456, tzinfo=UTC)


def _incident() -> Incident:
    return Incident(
        sys_id="a" * 32,
        number="INC0000001",
        short_description="x",
        sys_created_on=UPDATED,
        sys_updated_on=UPDATED,
    )


@pytest.fixture
def client():
    app = FastAPI()
    app.include_router(router)

    async def _db():
        yield None

    app.dependency_overrides[get_db] = _db
    app.dependency_overrides[authenticate_request] = lambda: AuthContext(
        "u" * 32, "admin", "basic"
    )
    return TestClient(app)


def _fake_list_records(captured: list):
    async def fake(db, table, conditions, *args, **kwargs):
        captured.append(conditions)
        return [_model_to_dict(_incident(), table)], 1

    return fake


def test_flake_table_list_uses_servicenow_timestamps(client):
    captured: list = []
    with patch("app.api.flake.table.list_records", _fake_list_records(captured)):
        response = client.get("/api/flake/table/incident")
    assert response.status_code == 200
    record = response.json()["result"][0]
    assert record["sys_updated_on"] == "2026-12-09 14:03:22"
    assert record["sys_created_on"] == "2026-12-09 14:03:22"


def test_flake_table_list_receives_comparison_condition(client):
    captured: list = []
    query = (
        "sys_updated_on>=javascript:gs.dateGenerate('2026-12-09','14:03:22')^ORDERBYsys_updated_on"
    )
    with patch("app.api.flake.table.list_records", _fake_list_records(captured)):
        response = client.get("/api/flake/table/incident", params={"sysparm_query": query})
    assert response.status_code == 200
    (condition,) = captured[0]
    assert (condition.field, condition.operator) == ("sys_updated_on", ">=")


def test_snow_format_does_not_leak_outside_flake_router(client):
    captured: list = []
    with patch("app.api.flake.table.list_records", _fake_list_records(captured)):
        client.get("/api/flake/table/incident")
    # Anything serializing outside the flake router (e.g. the v1 UI API) stays ISO-8601.
    assert _model_to_dict(_incident(), "incident")["sys_updated_on"] == UPDATED.isoformat()
