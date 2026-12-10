"""Test data builders: every test gets its own unique booking."""

from datetime import date, timedelta
import uuid
from typing import Any, Dict


def new_booking(**overrides: Any) -> Dict[str, Any]:
    checkin = date.today() + timedelta(days=30)
    booking = {
        "firstname": "Parmida",
        "lastname": f"Test-{uuid.uuid4().hex[:8]}",  # unique, so a filter finds only this booking
        "totalprice": 240,
        "depositpaid": True,
        "bookingdates": {
            "checkin": checkin.isoformat(),
            "checkout": (checkin + timedelta(days=3)).isoformat(),
        },
        "additionalneeds": "Breakfast",
    }
    booking.update(overrides)
    return booking
