import httpx
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.backend_client import BackendClient


@pytest.fixture
def sample_student():
    return {
        "id": 5,
        "name": "Alice Johnson",
        "email": "alice@school-admin.com",
        "systemAccess": True,
        "phone": "1234567890",
        "gender": "Female",
        "dob": "2010-04-12",
        "class": "Five",
        "section": "A",
        "roll": 12,
        "fatherName": "Robert Johnson",
        "fatherPhone": "1112223333",
        "motherName": "Mary Johnson",
        "motherPhone": "4445556666",
        "guardianName": None,
        "guardianPhone": None,
        "relationOfGuardian": None,
        "currentAddress": "123 Main St",
        "permanentAddress": "123 Main St",
        "admissionDate": "2020-01-15",
        "reporterName": "Admin User",
    }


@pytest.fixture
def client():
    return TestClient(app)


BASE_URL = "http://backend-test/api/v1"


@pytest.fixture
def backend_client():
    return BackendClient(
        base_url=BASE_URL,
        username="admin@school-admin.com",
        password="secret",
        client=httpx.Client(),
    )


def login_response():
    return httpx.Response(
        200,
        headers=[
            ("set-cookie", "accessToken=acc123; Path=/; HttpOnly; Secure"),
            ("set-cookie", "refreshToken=ref456; Path=/; HttpOnly; Secure"),
            ("set-cookie", "csrfToken=csrf789; Path=/; Secure"),
        ],
        json={"id": 1, "name": "Admin User", "role": "Admin"},
    )
