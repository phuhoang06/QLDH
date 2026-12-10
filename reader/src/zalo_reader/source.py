"""Hợp đồng giữa `runner` và nơi lấy tin (Zalo Web). Biên duy nhất cần giả lập khi kiểm thử."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from typing import Protocol

from .domain import RawMessage


class LoginState(StrEnum):
    OK = "ok"
    NEED_QR = "need_qr"
    LOADING = "loading"  # trang chưa vẽ xong, chưa biết


@dataclass(frozen=True)
class GroupOpened:
    """Kết quả mở một nhóm theo tên."""

    found: bool
    zalo_id: str | None = None
    reason: str = ""


class ZaloSource(Protocol):
    def login_state(self) -> LoginState: ...

    def capture_qr(self) -> bytes | None:
        """Ảnh PNG của Mã QR đang hiện, hoặc None nếu không có."""

    def open_group(self, name: str) -> GroupOpened: ...

    def read_messages(self) -> list[RawMessage]:
        """Các tin đang hiện trong nhóm đã mở. Chỉ đọc, không bấm gì."""
