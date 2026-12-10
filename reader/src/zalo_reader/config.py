"""Cấu hình lấy từ biến môi trường (12-factor); không có giá trị bí mật trong mã."""

from __future__ import annotations

import os
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

POLL_INTERVAL_SECONDS = 15


class ConfigError(ValueError):
    pass


@dataclass(frozen=True)
class Config:
    supabase_url: str
    service_key: str
    group_name: str
    profile_dir: Path
    headless: bool = True
    poll_interval_seconds: float = POLL_INTERVAL_SECONDS

    @classmethod
    def from_env(cls, env: Mapping[str, str] | None = None) -> Config:
        e = os.environ if env is None else env
        missing = [
            k for k in ("SUPABASE_URL", "SUPABASE_SERVICE_KEY", "ZALO_GROUP_NAME") if not e.get(k)
        ]
        if missing:
            raise ConfigError(f"Thiếu biến môi trường: {', '.join(missing)}")
        return cls(
            supabase_url=e["SUPABASE_URL"].rstrip("/"),
            service_key=e["SUPABASE_SERVICE_KEY"],
            group_name=e["ZALO_GROUP_NAME"].strip(),
            profile_dir=Path(e.get("ZALO_PROFILE_DIR", "./profile")),
            headless=e.get("READER_HEADLESS", "true").lower() not in ("0", "false", "no"),
            poll_interval_seconds=float(e.get("POLL_INTERVAL_SECONDS", POLL_INTERVAL_SECONDS)),
        )
