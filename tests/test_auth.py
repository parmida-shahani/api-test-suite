import pytest

from api.client import ADMIN


@pytest.mark.smoke
def test_health_check(client):
    assert client.ping().status_code == 201


@pytest.mark.smoke
def test_valid_credentials_return_a_token(client):
    resp = client.create_token(**ADMIN)
    assert resp.status_code == 200
    token = resp.json().get("token")
    assert isinstance(token, str) and len(token) >= 10


@pytest.mark.parametrize(
    "username, password",
    [("admin", "wrong"), ("nobody", "password123"), ("", "")],
    ids=["wrong-password", "unknown-user", "empty"],
)
def test_bad_credentials_return_no_token(client, username, password):
    resp = client.create_token(username, password)
    body = resp.json()
    assert "token" not in body
    assert body.get("reason") == "Bad credentials"


@pytest.mark.xfail(strict=True, reason="API bug: failed login returns 200 OK instead of 401 Unauthorized")
def test_bad_credentials_return_401(client):
    assert client.create_token("admin", "wrong").status_code == 401
