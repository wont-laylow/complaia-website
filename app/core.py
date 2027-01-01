from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # ==== Google Sheets ====
    GOOGLE_SHEET_URL: str = ""
    SERVICE_ACCOUNT_FILE: str = str(
        Path(__file__).resolve().parent.parent / "secrets" / "service_account.json"
    )

    # for prod
    GOOGLE_SERVICE_ACCOUNT_JSON: str | None = None

    # Pydantic v2 config
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
    )


settings = Settings()


def request_setting(request, name: str):
    """Read a Cloudflare binding when running on Workers, else local settings."""
    worker_env = request.scope.get("env")
    if worker_env is not None:
        try:
            value = getattr(worker_env, name)
        except AttributeError:
            value = None
        if value is not None:
            return str(value)

    return getattr(settings, name)
