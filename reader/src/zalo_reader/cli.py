"""Điểm vào: vòng đọc vô hạn, thử lại có lùi dần khi lỗi."""
from __future__ import annotations

import json
import logging
import random
import sys
import time

from .config import load_config
from .page import ZaloWebSource
from .runner import Runner
from .store import Store


class _JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        return json.dumps({"level": record.levelname, "logger": record.name,
                           "msg": record.getMessage()}, ensure_ascii=False)


def main() -> None:
    handler = logging.StreamHandler(sys.stderr)  # stdout để trống
    handler.setFormatter(_JsonFormatter())
    logging.basicConfig(level=logging.INFO, handlers=[handler])
    log = logging.getLogger("zalo_reader")

    cfg = load_config()
    store = Store(cfg.supabase_url, cfg.service_key)
    source = ZaloWebSource(cfg.profile_dir, cfg.headless)
    runner = Runner(source, store, cfg.groups)
    backoff = 5.0
    try:
        while True:
            try:
                n = runner.run_cycle()
                log.info("vòng đọc xong, %d tin gửi đi ghi", n)
                backoff = 5.0
                time.sleep(cfg.poll_interval_seconds)
            except Exception as exc:  # lỗi không phải đăng nhập: tự thử lại, không báo chủ shop
                log.exception("lỗi vòng đọc")
                try:
                    store.set_status(error=str(exc)[:500])
                except Exception:
                    pass
                time.sleep(backoff + random.uniform(0, backoff / 2))
                backoff = min(backoff * 2, 60.0)
    finally:
        source.close()


if __name__ == "__main__":
    main()
