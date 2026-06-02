"""Config from environment variables."""
import os


class Settings:
    # Backend API base URL (admin role bypasses the access-control check).
    backend_url: str = os.getenv("BACKEND_URL", "http://backend:5007/api/v1")
    admin_username: str = os.getenv("ADMIN_USERNAME", "admin@school-admin.com")
    admin_password: str = os.getenv("ADMIN_PASSWORD", "3OU4zn3q6Zh9")
    port: int = int(os.getenv("PORT", "8000"))
    request_timeout: float = float(os.getenv("REQUEST_TIMEOUT", "10"))


settings = Settings()
