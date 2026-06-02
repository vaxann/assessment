"""Client for the Node.js backend API (cookie JWT + CSRF auth)."""
import httpx

from .config import settings


class BackendError(Exception):
    pass


class StudentNotFound(BackendError):
    pass


class BackendAuthError(BackendError):
    pass


class BackendUnavailable(BackendError):
    pass


class BackendClient:
    def __init__(self, base_url=None, username=None, password=None, client=None):
        self._base_url = (base_url or settings.backend_url).rstrip("/")
        self._username = username or settings.admin_username
        self._password = password or settings.admin_password
        self._client = client or httpx.Client(timeout=settings.request_timeout)
        self._cookie_header = None
        self._csrf_token = None

    def login(self):
        try:
            resp = self._client.post(
                f"{self._base_url}/auth/login",
                json={"username": self._username, "password": self._password},
            )
        except httpx.RequestError as exc:
            raise BackendUnavailable(f"Backend unreachable during login: {exc}") from exc

        if resp.status_code != 200:
            raise BackendAuthError(f"Login failed with status {resp.status_code}")

        access = resp.cookies.get("accessToken")
        refresh = resp.cookies.get("refreshToken")
        csrf = resp.cookies.get("csrfToken")
        if not (access and refresh and csrf):
            raise BackendAuthError("Missing auth cookies in login response")

        # Cookies are Secure, so a jar won't resend them over plain HTTP.
        # Send the values back by hand instead.
        self._cookie_header = f"accessToken={access}; refreshToken={refresh}; csrfToken={csrf}"
        self._csrf_token = csrf

    def _auth_headers(self):
        return {"Cookie": self._cookie_header, "x-csrf-token": self._csrf_token}

    def get_student(self, student_id, _retry=True):
        if self._cookie_header is None:
            self.login()

        try:
            resp = self._client.get(
                f"{self._base_url}/students/{student_id}",
                headers=self._auth_headers(),
            )
        except httpx.RequestError as exc:
            raise BackendUnavailable(f"Backend unreachable: {exc}") from exc

        # Token expired / CSRF rotated: re-login once and retry.
        if resp.status_code in (401, 403) and _retry:
            self.login()
            return self.get_student(student_id, _retry=False)

        if resp.status_code == 404:
            raise StudentNotFound(f"Student {student_id} not found")

        if resp.status_code != 200:
            raise BackendAuthError(
                f"Unexpected status {resp.status_code} fetching student {student_id}"
            )

        return resp.json()

    def close(self):
        self._client.close()


backend_client = BackendClient()
