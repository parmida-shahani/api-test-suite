"""Create, read, update and delete bookings, plus access control."""

import pytest

from api.data import new_booking
from conftest import assert_schema


# --- create ------------------------------------------------------------------

@pytest.mark.smoke
def test_create_booking_returns_id_and_echoes_data(client):
    payload = new_booking()
    resp = client.create_booking(payload)
    assert resp.status_code == 200
    body = resp.json()
    assert_schema(body, "created_booking")
    assert body["booking"] == payload


def test_created_booking_can_be_read_back(client, booking):
    booking_id, payload = booking
    resp = client.get_booking(booking_id)
    assert resp.status_code == 200
    assert_schema(resp.json(), "booking")
    assert resp.json() == payload


def test_booking_without_additional_needs_is_accepted(client):
    payload = new_booking()
    del payload["additionalneeds"]
    resp = client.create_booking(payload)
    assert resp.status_code == 200
    assert "additionalneeds" not in resp.json()["booking"]


@pytest.mark.parametrize("missing", ["firstname", "lastname", "totalprice", "bookingdates"])
@pytest.mark.xfail(strict=True, reason="API bug: a booking with a missing required field returns 500 instead of 400")
def test_missing_required_field_returns_400(client, missing):
    payload = new_booking()
    del payload[missing]
    assert client.create_booking(payload).status_code == 400


# --- read --------------------------------------------------------------------

def test_list_bookings_matches_schema(client):
    resp = client.list_bookings()
    assert resp.status_code == 200
    assert_schema(resp.json(), "booking_ids")
    assert len(resp.json()) > 0


def test_filter_by_name_finds_the_booking(client, booking):
    booking_id, payload = booking
    resp = client.list_bookings(firstname=payload["firstname"], lastname=payload["lastname"])
    assert resp.status_code == 200
    assert [b["bookingid"] for b in resp.json()] == [booking_id]


def test_unknown_booking_returns_404(client):
    assert client.get_booking(999_999_999).status_code == 404


# --- update ------------------------------------------------------------------

def test_full_update_with_token(client, token, booking):
    booking_id, _ = booking
    updated = new_booking(firstname="Updated", totalprice=500, depositpaid=False)
    resp = client.update_booking(booking_id, updated, token)
    assert resp.status_code == 200
    assert resp.json() == updated
    assert client.get_booking(booking_id).json() == updated


def test_partial_update_changes_only_given_fields(client, token, booking):
    booking_id, payload = booking
    resp = client.patch_booking(booking_id, {"totalprice": 999}, token)
    assert resp.status_code == 200
    expected = {**payload, "totalprice": 999}
    assert client.get_booking(booking_id).json() == expected


@pytest.mark.parametrize("method", ["put", "patch", "delete"])
def test_changes_without_token_are_forbidden(client, booking, method):
    booking_id, payload = booking
    if method == "put":
        resp = client.update_booking(booking_id, new_booking(), token=None)
    elif method == "patch":
        resp = client.patch_booking(booking_id, {"totalprice": 1}, token=None)
    else:
        resp = client.delete_booking(booking_id, token=None)
    assert resp.status_code == 403
    assert client.get_booking(booking_id).json() == payload, "booking changed without authorisation"


def test_changes_with_invalid_token_are_forbidden(client, booking):
    booking_id, _ = booking
    assert client.patch_booking(booking_id, {"totalprice": 1}, token="not-a-real-token").status_code == 403


# --- delete ------------------------------------------------------------------

def test_deleted_booking_is_gone(client, token):
    booking_id = client.create_booking(new_booking()).json()["bookingid"]
    resp = client.delete_booking(booking_id, token)
    assert resp.status_code in (200, 201, 204)
    assert client.get_booking(booking_id).status_code == 404


@pytest.mark.xfail(strict=True, reason="API bug: a successful DELETE returns 201 Created instead of 200/204")
def test_delete_returns_200_or_204(client, token):
    booking_id = client.create_booking(new_booking()).json()["bookingid"]
    assert client.delete_booking(booking_id, token).status_code in (200, 204)
