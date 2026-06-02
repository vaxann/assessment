import httpx
import pytest
import respx

from app.backend_client import (
    StudentNotFound,
    BackendAuthError,
    BackendUnavailable,
)
from tests.conftest import BASE_URL, login_response


@respx.mock
def test_login_extracts_tokens_and_builds_headers(backend_client):
    respx.post(f"{BASE_URL}/auth/login").mock(return_value=login_response())

    backend_client.login()

    headers = backend_client._auth_headers()
    assert headers["x-csrf-token"] == "csrf789"
    assert "accessToken=acc123" in headers["Cookie"]
    assert "refreshToken=ref456" in headers["Cookie"]
    assert "csrfToken=csrf789" in headers["Cookie"]


@respx.mock
def test_login_failure_raises_auth_error(backend_client):
    respx.post(f"{BASE_URL}/auth/login").mock(return_value=httpx.Response(401))
    with pytest.raises(BackendAuthError):
        backend_client.login()


@respx.mock
def test_get_student_sends_auth_headers(backend_client, sample_student):
    respx.post(f"{BASE_URL}/auth/login").mock(return_value=login_response())
    route = respx.get(f"{BASE_URL}/students/5").mock(
        return_value=httpx.Response(200, json=sample_student)
    )

    result = backend_client.get_student(5)

    assert result == sample_student
    sent = route.calls.last.request
    assert sent.headers["x-csrf-token"] == "csrf789"
    assert "accessToken=acc123" in sent.headers["cookie"]


@respx.mock
def test_get_student_caches_token(backend_client, sample_student):
    login = respx.post(f"{BASE_URL}/auth/login").mock(return_value=login_response())
    respx.get(f"{BASE_URL}/students/5").mock(
        return_value=httpx.Response(200, json=sample_student)
    )

    backend_client.get_student(5)
    backend_client.get_student(5)

    # Login happens only once; the cached cookie/csrf are reused.
    assert login.call_count == 1


@respx.mock
def test_get_student_404_raises_not_found(backend_client):
    respx.post(f"{BASE_URL}/auth/login").mock(return_value=login_response())
    respx.get(f"{BASE_URL}/students/999").mock(
        return_value=httpx.Response(404, json={"message": "Student not found"})
    )

    with pytest.raises(StudentNotFound):
        backend_client.get_student(999)


@respx.mock
def test_get_student_relogins_once_on_401(backend_client, sample_student):
    login = respx.post(f"{BASE_URL}/auth/login").mock(return_value=login_response())
    respx.get(f"{BASE_URL}/students/5").mock(
        side_effect=[
            httpx.Response(401),
            httpx.Response(200, json=sample_student),
        ]
    )

    result = backend_client.get_student(5)

    assert result == sample_student
    # Initial lazy login + one re-login after the 401.
    assert login.call_count == 2


@respx.mock
def test_get_student_persistent_401_raises_auth_error(backend_client):
    respx.post(f"{BASE_URL}/auth/login").mock(return_value=login_response())
    respx.get(f"{BASE_URL}/students/5").mock(return_value=httpx.Response(403))

    with pytest.raises(BackendAuthError):
        backend_client.get_student(5)


@respx.mock
def test_get_student_connection_error_raises_unavailable(backend_client):
    respx.post(f"{BASE_URL}/auth/login").mock(return_value=login_response())
    respx.get(f"{BASE_URL}/students/5").mock(side_effect=httpx.ConnectError("boom"))

    with pytest.raises(BackendUnavailable):
        backend_client.get_student(5)
