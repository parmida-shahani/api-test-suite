"""A small client for the Restful-Booker API, so tests read as intent, not HTTP plumbing.

Restful-Booker (https://restful-booker.herokuapp.com) is a public hotel-booking
API made for practising API testing. It resets its data every few minutes and
contains some deliberate bugs.
"""

import os
from typing import Any, Dict, Optional

import requests

BASE_URL = os.getenv("BOOKER_URL", "https://restful-booker.herokuapp.com")
ADMIN = {"username": "admin", "password": "password123"}


class BookerClient:
    def __init__(self, base_url: str = BASE_URL, timeout_s: float = 30) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout_s = timeout_s
        self.session = requests.Session()
        self.session.headers.update({"Content-Type": "application/json", "Accept": "application/json"})

    def _url(self, path: str) -> str:
        return f"{self.base_url}{path}"

    # --- auth ----------------------------------------------------------------
    def create_token(self, username: str, password: str) -> requests.Response:
        return self.session.post(self._url("/auth"), json={"username": username, "password": password}, timeout=self.timeout_s)

    @staticmethod
    def auth_cookie(token: str) -> Dict[str, str]:
        return {"Cookie": f"token={token}"}

    # --- bookings ------------------------------------------------------------
    def ping(self) -> requests.Response:
        return self.session.get(self._url("/ping"), timeout=self.timeout_s)

    def list_bookings(self, **filters: Any) -> requests.Response:
        return self.session.get(self._url("/booking"), params=filters, timeout=self.timeout_s)

    def get_booking(self, booking_id: int) -> requests.Response:
        return self.session.get(self._url(f"/booking/{booking_id}"), timeout=self.timeout_s)

    def create_booking(self, payload: Dict[str, Any]) -> requests.Response:
        return self.session.post(self._url("/booking"), json=payload, timeout=self.timeout_s)

    def update_booking(self, booking_id: int, payload: Dict[str, Any], token: Optional[str]) -> requests.Response:
        headers = self.auth_cookie(token) if token else {}
        return self.session.put(self._url(f"/booking/{booking_id}"), json=payload, headers=headers, timeout=self.timeout_s)

    def patch_booking(self, booking_id: int, payload: Dict[str, Any], token: Optional[str]) -> requests.Response:
        headers = self.auth_cookie(token) if token else {}
        return self.session.patch(self._url(f"/booking/{booking_id}"), json=payload, headers=headers, timeout=self.timeout_s)

    def delete_booking(self, booking_id: int, token: Optional[str]) -> requests.Response:
        headers = self.auth_cookie(token) if token else {}
        return self.session.delete(self._url(f"/booking/{booking_id}"), headers=headers, timeout=self.timeout_s)
