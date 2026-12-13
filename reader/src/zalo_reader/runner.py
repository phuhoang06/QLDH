"""Một vòng đọc: đăng nhập nếu cần, mở từng nhóm theo dõi, ghi tin."""
from __future__ import annotations

import logging
import time
from typing import Callable

from .domain import normalize
from .source import ZaloSource
from .store import Store

log = logging.getLogger("zalo_reader")


class Runner:
    def __init__(self, source: ZaloSource, store: Store, groups: tuple[str, ...],
                 sleep: Callable[[float], None] = time.sleep, qr_poll_seconds: float = 2):
        self.source, self.store, self.groups = source, store, groups
        self._sleep, self._qr_poll = sleep, qr_poll_seconds

    def ensure_logged_in(self) -> None:
        """Chờ chủ shop quét QR trên màn hình quản lý (5.1, 5.5, 5.6)."""
        if self.source.is_logged_in():
            return
        self.store.set_status(session_state="need_qr")
        while not self.source.is_logged_in():
            png = self.source.qr_png()
            if png:
                self.store.show_qr(png)
            self._sleep(self._qr_poll)
        self.store.clear_qr()
        self.store.set_status(session_state="ok")
        log.info("đăng nhập Zalo thành công")

    def run_cycle(self) -> int:
        """Trả số tin đã gửi đi ghi."""
        self.ensure_logged_in()
        written = 0
        for name in self.groups:
            opened = self.source.open_group(name)
            if opened.zalo_id is None:
                log.warning("bỏ qua nhóm %r: %s", name, opened.reason)
                continue
            group_id = self.store.upsert_group(name, opened.zalo_id)
            msgs, skipped = normalize(self.source.read_messages())
            for reason in skipped:
                log.warning("bỏ tin ở nhóm %r: %s", name, reason)
            ctv_ids: dict[str, int] = {}
            items = []
            for m in msgs:
                if m.sender_zalo_id not in ctv_ids:
                    ctv_ids[m.sender_zalo_id] = self.store.upsert_ctv(m.sender_zalo_id, m.sender_name)
                items.append((ctv_ids[m.sender_zalo_id], m))
            self.store.insert_messages(group_id, opened.zalo_id, items)
            written += len(items)
        self.store.set_status(session_state="ok", success=True)
        return written
