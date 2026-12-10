"""Điểm vào: vòng đọc định kỳ."""

from __future__ import annotations

import logging
import sys
import time

from .config import Config, ConfigError
from .page import ZaloWeb
from .runner import Runner
from .store import SupabaseStore

log = logging.getLogger("zalo_reader")


def main() -> int:
    logging.basicConfig(level=logging.INFO, stream=sys.stderr)
    try:
        cfg = Config.from_env()
    except ConfigError as e:
        log.error("%s", e)
        return 2
    store = SupabaseStore(cfg.supabase_url, cfg.service_key)
    web = ZaloWeb(cfg.profile_dir, headless=cfg.headless)
    runner = Runner(web, store, cfg.group_name)
    try:
        while True:
            try:
                runner.step()
            except Exception as e:  # noqa: BLE001 - T5 thay bằng thử lại có lùi dần
                log.exception("Vòng đọc lỗi")
                store.set_status(last_error=str(e)[:500])
            time.sleep(cfg.poll_interval_seconds)
    finally:
        web.close()


if __name__ == "__main__":
    raise SystemExit(main())
