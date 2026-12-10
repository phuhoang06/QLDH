"""Ghi vào Supabase qua REST (PostgREST), dùng khoá dịch vụ lấy từ môi trường."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

import httpx

from .domain import Message

_TIMEOUT = httpx.Timeout(15.0)


class StoreError(RuntimeError):
    pass


class SupabaseStore:
    def __init__(self, url: str, service_key: str, client: httpx.Client | None = None) -> None:
        self._client = client or httpx.Client(
            base_url=f"{url.rstrip('/')}/rest/v1",
            headers={
                "apikey": service_key,
                "Authorization": f"Bearer {service_key}",
                "Content-Type": "application/json",
            },
            timeout=_TIMEOUT,
        )

    def _send(self, method: str, path: str, *, prefer: str | None = None, **kw: Any) -> Any:
        headers = {"Prefer": prefer} if prefer else {}
        resp = self._client.request(method, path, headers=headers, **kw)
        if resp.status_code >= 400:
            raise StoreError(f"{method} {path} -> {resp.status_code}: {resp.text[:300]}")
        return resp.json() if resp.content else None

    # --- nhóm và ctv -----------------------------------------------------------------
    def upsert_group(self, name: str, zalo_id: str | None) -> str:
        rows = self._send(
            "POST",
            "/zalo_group?on_conflict=name",
            prefer="resolution=merge-duplicates,return=representation",
            json=[{"name": name, "zalo_id": zalo_id}],
        )
        return rows[0]["id"]

    def upsert_ctvs(self, names_by_zalo_id: dict[str, str]) -> dict[str, str]:
        """Tạo ctv mới và cập nhật Tên Zalo (1.3, 1.9). Trả về {zalo_id: ctv.id}."""
        if not names_by_zalo_id:
            return {}
        rows = self._send(
            "POST",
            "/ctv?on_conflict=zalo_id",
            prefer="resolution=merge-duplicates,return=representation",
            json=[{"zalo_id": z, "zalo_name": n} for z, n in names_by_zalo_id.items()],
        )
        return {r["zalo_id"]: r["id"] for r in rows}

    # --- tin -------------------------------------------------------------------------
    def insert_messages(
        self, group_id: str, ctv_ids: dict[str, str], messages: list[Message]
    ) -> int:
        """Ghi tin, bỏ qua tin trùng (1.2). Trả về số tin mới."""
        if not messages:
            return 0
        rows = [
            {
                "dedupe_key": m.dedupe_key,
                "ctv_id": ctv_ids[m.sender_zalo_id],
                "group_id": group_id,
                "kind": m.kind.value,
                "body": m.body,
                "sent_at": m.sent_at.isoformat(),
            }
            for m in messages
        ]
        inserted = self._send(
            "POST",
            "/message?on_conflict=dedupe_key",
            prefer="resolution=ignore-duplicates,return=representation",
            json=rows,
        )
        return len(inserted or [])

    # --- trạng thái và đăng nhập ---------------------------------------------------
    def set_status(self, **fields: Any) -> None:
        """Ghi `reader_status` (một hàng). Chỉ cập nhật các cột được truyền."""
        body = {"id": True, "updated_at": datetime.now(UTC).isoformat(), **fields}
        self._send(
            "POST",
            "/reader_status?on_conflict=id",
            prefer="resolution=merge-duplicates",
            json=[body],
        )

    def upsert_login_request(self, qr_image_b64: str) -> None:
        """Tạo Yêu cầu đăng nhập Zalo, hoặc cập nhật Mã QR nếu đã có (5.1, 5.5)."""
        existing = self._send("GET", "/zalo_login_request?select=id,qr_image&limit=1")
        now = datetime.now(UTC).isoformat()
        if existing:
            if existing[0]["qr_image"] != qr_image_b64:
                self._send(
                    "PATCH",
                    f"/zalo_login_request?id=eq.{existing[0]['id']}",
                    json={"qr_image": qr_image_b64, "updated_at": now},
                )
            return
        self._send("POST", "/zalo_login_request", json=[{"qr_image": qr_image_b64}])

    def clear_login_request(self) -> None:
        """Xoá Yêu cầu đăng nhập cùng Mã QR sau khi đăng nhập xong (5.6)."""
        self._send("DELETE", "/zalo_login_request?id=not.is.null")
