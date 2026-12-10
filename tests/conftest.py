import json
from pathlib import Path

import pytest
import requests
from jsonschema import validate

from api.client import ADMIN, BookerClient
from api.data import new_booking

SCHEMAS = Path(__file__).resolve().parents[1] / "schemas"


def assert_schema(instance, schema_name: str) -> None:
    """Fail with a readable message if the JSON does not match schemas/<schema_name>.json."""
    schema = json.loads((SCHEMAS / f"{schema_name}.json").read_text())
    validate(instance=instance, schema=schema)


@pytest.fixture(scope="session")
def client() -> BookerClient:
    c = BookerClient()
    try:
        up = c.ping().status_code == 201
    except requests.RequestException:
        up = False
    if not up:
        pytest.skip(f"Restful-Booker is not reachable at {c.base_url}")
    return c


@pytest.fixture(scope="session")
def token(client) -> str:
    resp = client.create_token(**ADMIN)
    assert resp.status_code == 200, resp.text
    return resp.json()["token"]


@pytest.fixture
def booking(client, token):
    """A fresh booking for one test, deleted afterwards (if it still exists)."""
    payload = new_booking()
    resp = client.create_booking(payload)
    assert resp.status_code == 200, resp.text
    booking_id = resp.json()["bookingid"]
    yield booking_id, payload
    client.delete_booking(booking_id, token)
