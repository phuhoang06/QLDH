"""Một vòng đọc: kiểm tra đăng nhập, mở nhóm, đọc, chuẩn hoá, ghi."""

from __future__ import annotations

import base64
import logging
from dataclasses import dataclass
from datetime import UTC, datetime

from .domain import normalize
from .source import LoginState, ZaloSource
from .store import SupabaseStore

log = logging.getLogger("zalo_reader")


@dataclass(frozen=True)
class StepResult:
    state: LoginState
    read: int = 0
    stored: int = 0


class Runner:
    def __init__(self, source: ZaloSource, store: SupabaseStore, group_name: str) -> None:
        self._source = source
        self._store = store
        self._group_name = group_name
        self._was_need_qr = False

    def step(self) -> StepResult:
        state = self._source.login_state()
        if state is LoginState.LOADING:
            return StepResult(state)
        if state is LoginState.NEED_QR:
            self._publish_qr()
            return StepResult(state)
        if self._was_need_qr:
            # Đăng nhập xong: xoá Mã QR, báo đã đăng nhập (5.2, 5.6).
            self._store.clear_login_request()
            self._store.set_status(session_state="ok")
            self._was_need_qr = False
            log.info("Đã đăng nhập Zalo; xoá yêu cầu đăng nhập")
        read, stored = self._read_group()
        self._store.set_status(
            session_state="ok",
            last_success_at=datetime.now(UTC).isoformat(),
            last_error=None,
        )
        return StepResult(state, read, stored)

    def _publish_qr(self) -> None:
        png = self._source.capture_qr()
        if png is None:
            return
        self._store.upsert_login_request(base64.b64encode(png).decode("ascii"))
        if not self._was_need_qr:
            self._store.set_status(session_state="need_qr")
            self._was_need_qr = True
            log.info("Cần quét Mã QR; đã gửi yêu cầu đăng nhập")

    def _read_group(self) -> tuple[int, int]:
        opened = self._source.open_group(self._group_name)
        if not opened.found:
            log.warning("Không mở được nhóm %r: %s", self._group_name, opened.reason)
            return 0, 0
        raws = self._source.read_messages()
        messages = normalize(opened.zalo_id or self._group_name, raws)
        group_id = self._store.upsert_group(self._group_name, opened.zalo_id)
        names: dict[str, str] = {}
        for m in messages:  # tin xếp cũ→mới nên tên sau cùng là tên mới nhất (1.9)
            names[m.sender_zalo_id] = m.sender_name
        ctv_ids = self._store.upsert_ctvs(names)
        stored = self._store.insert_messages(group_id, ctv_ids, messages)
        log.info("Đọc %d tin, ghi mới %d", len(messages), stored)
        return len(messages), stored
