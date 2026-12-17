import os
from pathlib import Path

from dotenv import load_dotenv
from pydantic import field_validator
from pydantic_settings import BaseSettings

load_dotenv(Path(__file__).resolve().parents[2] / ".env")


class Settings(BaseSettings):
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    model: str = os.getenv("AI_MODEL", "gpt-4o-mini")
    temperature: float = float(os.getenv("AI_TEMPERATURE", "0.6"))
    # Global on/off switch for the AI feature.
    ai_enabled: bool = os.getenv("AI_ENABLED", "true").lower() not in ("0", "false", "no")
    # Optional organization-level grant/restriction policy. Comma-separated org IDs.
    ai_org_allowlist: str = os.getenv("AI_ORG_ALLOWLIST", "")
    ai_org_blocklist: str = os.getenv("AI_ORG_BLOCKLIST", "")
    ai_allowed_roles: str = os.getenv("AI_ALLOWED_ROLES", "")
    # One key, or several comma-separated (e.g. one per consuming app, or old
    # and new during a rotation).
    api_token: str = os.getenv("AI_API_TOKEN", "")
    # Comma-separated browser origins allowed to call the API cross-origin,
    # e.g. "https://builder.foundryfx.com". Empty = same-origin only.
    cors_origins: str = os.getenv("CORS_ORIGINS", "")
    # The built-in web page drafts via /v1/ui/sales-message without a key,
    # limited per visitor IP and overall within a rolling window.
    ui_enabled: bool = os.getenv("UI_ENABLED", "true").lower() not in ("0", "false", "no")
    ui_rate_limit: int = int(os.getenv("UI_RATE_LIMIT", "30"))
    ui_rate_limit_global: int = int(os.getenv("UI_RATE_LIMIT_GLOBAL", "300"))
    ui_rate_window_seconds: int = int(os.getenv("UI_RATE_WINDOW_SECONDS", "600"))
    # Neon Postgres connection string (pooled). Empty = no database.
    database_url: str = os.getenv("DATABASE_URL", "")
    # Drafts (and their rankings) hold client details: delete them after this many days. 0 = keep.
    draft_retention_days: int = int(os.getenv("DRAFT_RETENTION_DAYS", "90"))
    # The usage log holds no client details. 0 = keep.
    usage_retention_days: int = int(os.getenv("USAGE_RETENTION_DAYS", "365"))

    model_config = {"case_sensitive": False}

    @field_validator("*", mode="before")
    @classmethod
    def _strip_whitespace(cls, value):
        """Hosting dashboards easily add a trailing newline or space to a pasted value
        (e.g. UI_ENABLED='true\n' or a key ending in '\n'); ignore it everywhere."""
        return value.strip() if isinstance(value, str) else value

    @property
    def api_tokens(self) -> list[str]:
        return [t.strip() for t in self.api_token.split(",") if t.strip()]

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip().rstrip("/") for o in self.cors_origins.split(",") if o.strip()]

    @property
    def org_allowlist(self) -> set[str]:
        return {org.strip() for org in self.ai_org_allowlist.split(",") if org.strip()}

    @property
    def org_blocklist(self) -> set[str]:
        return {org.strip() for org in self.ai_org_blocklist.split(",") if org.strip()}

    @property
    def allowed_roles(self) -> set[str]:
        return {role.strip().lower() for role in self.ai_allowed_roles.split(",") if role.strip()}

    @property
    def key_configured(self) -> bool:
        return bool(self.openai_api_key) and not self.openai_api_key.startswith("sk-...")

    @property
    def db_configured(self) -> bool:
        return bool(self.database_url.strip())

    @property
    def auth_required(self) -> bool:
        return bool(self.api_tokens)


settings = Settings()