"""Mô hình nghiệp vụ thuần: không biết gì về Playwright hay Supabase."""

from __future__ import annotations

import hashlib
import re
from collections import Counter
from dataclasses import dataclass
from datetime import UTC, datetime
from enum import StrEnum

# Giờ gửi trước năm 2020 coi là không hợp lệ (design §6).
MIN_VALID_MS = int(datetime(2020, 1, 1, tzinfo=UTC).timestamp() * 1000)

# Mã trên trang có dạng `...@<giờ ms>_<zalo_id người gửi>_<mã hội thoại>`.
_ID_RE = re.compile(r"(?:^|[^0-9])(\d{12,14})_(\d+)(?:_|$)")


class Kind(StrEnum):
    TEXT = "text"
    IMAGE = "image"
    OTHER = "other"


@dataclass(frozen=True)
class RawMessage:
    """Một tin như `reader` thấy trên trang, chưa chuẩn hoá."""

    dom_id: str
    sender_zalo_id: str
    sender_name: str
    kind: Kind
    text: str
    sent_ms: int | None
    is_self: bool
    image_src: str | None = None


@dataclass(frozen=True)
class Message:
    """Tin đã chuẩn hoá, sẵn sàng ghi."""

    message_id: str
    dedupe_key: str
    sender_zalo_id: str
    sender_name: str
    kind: Kind
    body: str
    sent_at: datetime
    image_src: str | None = None


def parse_dom_id(dom_id: str) -> tuple[int, str] | None:
    """Tách (giờ ms, zalo_id người gửi) từ mã tin trên trang; None nếu không có."""
    m = _ID_RE.search(dom_id or "")
    if not m:
        return None
    return int(m.group(1)), m.group(2)


def is_valid_time(ms: int | None) -> bool:
    return ms is not None and ms >= MIN_VALID_MS


def _fallback_id(raw: RawMessage, ordinal: int) -> str:
    digest = hashlib.sha1(f"{raw.sender_zalo_id}\x1f{raw.text}\x1f{ordinal}".encode()).hexdigest()[
        :16
    ]
    return f"{raw.sent_ms}_h{digest}"


def normalize(group_zalo_key: str, raws: list[RawMessage]) -> list[Message]:
    """Lọc tin của chính mình và tin sai giờ, rồi gắn `dedupe_key` (design §3).

    `group_zalo_key` là khoá nhóm ghép vào `dedupe_key`. Hai tin giống hệt nhau không
    có mã trên trang được phân biệt bằng số thứ tự trong các tin giống hệt trước đó.
    """
    out: list[Message] = []
    seen: Counter[tuple[str, str, int | None]] = Counter()
    for raw in raws:
        if raw.is_self or not is_valid_time(raw.sent_ms):
            continue
        parsed = parse_dom_id(raw.dom_id)
        if parsed:
            message_id = f"{parsed[0]}_{parsed[1]}"
        else:
            sig = (raw.sender_zalo_id, raw.text, raw.sent_ms)
            message_id = _fallback_id(raw, seen[sig])
            seen[sig] += 1
        assert raw.sent_ms is not None
        out.append(
            Message(
                message_id=message_id,
                dedupe_key=f"{group_zalo_key}/{message_id}",
                sender_zalo_id=raw.sender_zalo_id,
                sender_name=raw.sender_name or raw.sender_zalo_id,
                kind=raw.kind,
                body=raw.text if raw.kind is Kind.TEXT else "",
                sent_at=datetime.fromtimestamp(raw.sent_ms / 1000, tz=UTC),
                image_src=raw.image_src,
            )
        )
    return out
