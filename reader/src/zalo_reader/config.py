"""Cấu hình lấy từ biến môi trường (12-factor)."""
from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Config:
    supabase_url: str
    service_key: str
    groups: tuple[str, ...]
    profile_dir: str
    poll_interval_seconds: float = 15
    headless: bool = True


def load_config(env: dict[str, str] | None = None) -> Config:
    env = dict(os.environ) if env is None else env
    missing = [k for k in ("SUPABASE_URL", "SUPABASE_SERVICE_KEY", "WATCHED_GROUPS") if not env.get(k)]
    if missing:
        raise ValueError(f"Thiếu biến môi trường: {', '.join(missing)}")
    groups = tuple(g.strip() for g in env["WATCHED_GROUPS"].split("|") if g.strip())
    if not groups:
        raise ValueError("WATCHED_GROUPS không có nhóm nào")
    return Config(
        supabase_url=env["SUPABASE_URL"].rstrip("/"),
        service_key=env["SUPABASE_SERVICE_KEY"],
        groups=groups,
        profile_dir=env.get("PROFILE_DIR", "./profile"),
        poll_interval_seconds=float(env.get("POLL_INTERVAL_SECONDS", "15")),
        headless=env.get("HEADLESS", "true").lower() != "false",
    )
