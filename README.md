# API Test Suite

[![api-tests](https://github.com/parmida-shahani/api-test-suite/actions/workflows/api-tests.yml/badge.svg)](https://github.com/parmida-shahani/api-test-suite/actions/workflows/api-tests.yml)

Automated tests for [Restful-Booker](https://restful-booker.herokuapp.com), a public hotel-booking REST API built for practising API testing. Written in **Python** with **Pytest**, **requests** and **JSON Schema**, and run on every push and every Monday.

## What is tested

| Area | Tests | Examples |
| :--- | ---: | :--- |
| Health and authentication | 6 | `/ping`, token for valid credentials, 3 bad-credential cases |
| Create | 6 | Response matches schema and echoes the data, optional field left out, 4 missing required fields |
| Read | 4 | Read back a booking, list matches schema, filter by name finds exactly one booking, unknown id → 404 |
| Update | 6 | Full update (PUT), partial update (PATCH) changes only one field, PUT/PATCH/DELETE without a token → 403, invalid token → 403 |
| Delete | 2 | Deleted booking returns 404 afterwards |
| **Total** | **24** | |

### Bugs the suite documents

The API has some deliberate bugs. Each one has a test that states the **correct** behaviour, marked `xfail(strict=True)`: it is expected to fail while the bug exists, and the suite turns red if the API is ever fixed, so the test gets updated instead of silently passing.

| Expected (HTTP standard) | Actual | Tests |
| :--- | :--- | ---: |
| Failed login → `401 Unauthorized` | `200 OK` with `{"reason": "Bad credentials"}` | 1 |
| Booking with a missing required field → `400 Bad Request` | `500 Internal Server Error` | 4 |
| Successful delete → `200 OK` or `204 No Content` | `201 Created` | 1 |

## Design

```text
api-test-suite/
├── api/
│   ├── client.py        # BookerClient: one method per endpoint
│   └── data.py          # new_booking(): unique test data for every test
├── schemas/             # JSON Schemas for the responses
├── tests/
│   ├── conftest.py      # session token, a booking fixture that cleans up after itself
│   ├── test_auth.py
│   └── test_bookings.py
└── .github/workflows/api-tests.yml
```

- **Every test creates its own data** with a unique last name and deletes it afterwards, so tests don't depend on each other or on what's already in the shared API.
- **Responses are checked against JSON Schemas**, not just status codes.
- **Access control is tested both ways**: a change without a valid token must be refused *and* the booking must be unchanged afterwards.
- **If the API is down**, the suite skips instead of reporting 24 false failures.

## Run it

```bash
pip install -r requirements.txt
pytest                 # all tests, HTML report in reports/report.html
pytest -m smoke        # 3 quick checks
```

Point it at another instance with `BOOKER_URL=http://localhost:3001 pytest`.
