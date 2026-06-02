import pytest

from app import main
from app.backend_client import (
    StudentNotFound,
    BackendAuthError,
    BackendUnavailable,
)


def test_health(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_report_success(client, sample_student, monkeypatch):
    monkeypatch.setattr(main.backend_client, "get_student", lambda sid: sample_student)

    resp = client.get("/api/v1/students/5/report")

    assert resp.status_code == 200
    assert resp.headers["content-type"] == "application/pdf"
    assert 'attachment; filename="student_5_report.pdf"' in resp.headers["content-disposition"]
    assert resp.content.startswith(b"%PDF")


@pytest.mark.parametrize(
    "exc,expected_status",
    [
        (StudentNotFound, 404),
        (BackendAuthError, 502),
        (BackendUnavailable, 503),
    ],
)
def test_report_error_mapping(client, monkeypatch, exc, expected_status):
    def _raise(sid):
        raise exc("boom")

    monkeypatch.setattr(main.backend_client, "get_student", _raise)

    resp = client.get("/api/v1/students/5/report")

    assert resp.status_code == expected_status
