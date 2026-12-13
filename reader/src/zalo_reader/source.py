"""Giao diện nguồn tin (Zalo Web). Runner chỉ phụ thuộc vào đây."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from .domain import RawMessage


@dataclass(frozen=True)
class OpenedGroup:
    zalo_id: str | None
    reason: str = ""  # lý do không mở được (5.3, 5.8)


class ZaloSource(Protocol):
    def is_logged_in(self) -> bool: ...
    def qr_png(self) -> bytes | None: ...
    def open_group(self, name: str) -> OpenedGroup: ...
    def read_messages(self) -> list[RawMessage]: ...
    def close(self) -> None: ...
