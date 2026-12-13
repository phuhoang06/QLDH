"""Quy tắc nghiệp vụ thuần: chuẩn hoá tên, khoá chống trùng, mã tin."""
from __future__ import annotations

import hashlib
import re
import unicodedata
from dataclasses import dataclass
from datetime import datetime, timezone

KINDS = ("text", "image", "file", "voice", "video", "sticker", "other")
MIN_VALID_YEAR = 2020
_MSG_ID = re.compile(r"@(\d{10,13})_(\d+)(?:_|$)")


@dataclass(frozen=True)
class RawMessage:
    """Một tin đọc từ trang, trước khi chuẩn hoá."""
    dom_id: str
    sender_zalo_id: str | None
    sender_name: str
    kind: str
    body: str
    is_self: bool


@dataclass(frozen=True)
class Message:
    zalo_message_id: str
    sender_zalo_id: str
    sender_name: str
    kind: str
    body: str
    sent_at: datetime


def normalize_name(name: str) -> str:
    """Bỏ dấu, `đ`→`d`, không phân biệt hoa thường, gộp khoảng trắng."""
    s = name.replace("đ", "d").replace("Đ", "D")
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return " ".join(s.lower().split())


def dedupe_key(group_zalo_id: str, zalo_message_id: str) -> str:
    return f"{group_zalo_id}/{zalo_message_id}"


def parse_message_id(dom_id: str) -> tuple[int, str] | None:
    """`...@<giờ ms>_<zalo_id>_...` → (giờ ms, zalo_id)."""
    m = _MSG_ID.search(dom_id or "")
    if not m:
        return None
    ts = int(m.group(1))
    if len(m.group(1)) == 10:
        ts *= 1000
    return ts, m.group(2)


def normalize(raws: list[RawMessage]) -> tuple[list[Message], list[str]]:
    """Trả (tin hợp lệ, lý do các tin bị bỏ). Bỏ tin của chính mình (1.12).

    Tin không đọc được giờ gửi bị bỏ và ghi lý do; tin giống hệt nhau cùng giờ
    nhưng không có mã riêng được đánh số thứ tự để không bị coi là một (R-11).
    """
    out: list[Message] = []
    skipped: list[str] = []
    for r in raws:
        if r.is_self:
            continue
        parsed = parse_message_id(r.dom_id)
        if parsed is None:
            skipped.append(f"không đọc được giờ gửi: {r.dom_id!r}")
            continue
        ts_ms, id_sender = parsed
        sent_at = datetime.fromtimestamp(ts_ms / 1000, tz=timezone.utc)
        if sent_at.year < MIN_VALID_YEAR:
            skipped.append(f"giờ gửi không hợp lệ: {r.dom_id!r}")
            continue
        sender = r.sender_zalo_id or id_sender
        kind = r.kind if r.kind in KINDS else "other"
        body = r.body if kind == "text" else ""
        out.append(Message(f"{ts_ms}_{sender}", sender, r.sender_name, kind, body, sent_at))
    # Cùng mã (cùng giờ ms, cùng người gửi) nhưng khác tin: thêm số thứ tự.
    counts: dict[str, int] = {}
    final: list[Message] = []
    for m in out:
        n = counts.get(m.zalo_message_id, 0)
        counts[m.zalo_message_id] = n + 1
        if n:
            digest = hashlib.sha1(f"{m.sender_zalo_id}|{m.body}|{n}".encode()).hexdigest()[:10]
            m = Message(f"{m.zalo_message_id}_h{digest}", m.sender_zalo_id, m.sender_name, m.kind, m.body, m.sent_at)
        final.append(m)
    return final, skipped
