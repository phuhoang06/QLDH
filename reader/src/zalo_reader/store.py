"""Ghi vào Supabase qua REST (PostgREST) bằng khoá dịch vụ."""
from __future__ import annotations

import base64
from datetime import datetime, timezone

import httpx

from .domain import Message, dedupe_key


class Store:
    def __init__(self, base_url: str, service_key: str, client: httpx.Client | None = None):
        self._http = client or httpx.Client(timeout=15)
        self._base = f"{base_url}/rest/v1"
        self._headers = {
            "apikey": service_key,
            "Authorization": f"Bearer {service_key}",
            "Content-Type": "application/json",
        }

    def _send(self, method: str, path: str, prefer: str | None = None, **kw) -> httpx.Response:
        headers = dict(self._headers)
        if prefer:
            headers["Prefer"] = prefer
        resp = self._http.request(method, f"{self._base}/{path}", headers=headers, **kw)
        resp.raise_for_status()
        return resp

    def upsert_group(self, name: str, zalo_id: str) -> int:
        r = self._send("POST", "zalo_group?on_conflict=zalo_id",
                       "resolution=merge-duplicates,return=representation",
                       json={"name": name, "zalo_id": zalo_id})
        return r.json()[0]["id"]

    def upsert_ctv(self, zalo_id: str, zalo_name: str) -> int:
        r = self._send("POST", "ctv?on_conflict=zalo_id",
                       "resolution=merge-duplicates,return=representation",
                       json={"zalo_id": zalo_id, "zalo_name": zalo_name})
        return r.json()[0]["id"]

    def insert_messages(self, group_id: int, group_zalo_id: str, items: list[tuple[int, Message]]) -> None:
        """`items` là (ctv_id, tin). Khoá duy nhất bỏ qua tin đã có (1.2)."""
        if not items:
            return
        rows = [{
            "dedupe_key": dedupe_key(group_zalo_id, m.zalo_message_id),
            "zalo_message_id": m.zalo_message_id,
            "ctv_id": ctv_id,
            "group_id": group_id,
            "kind": m.kind,
            "body": m.body,
            "sent_at": m.sent_at.isoformat(),
        } for ctv_id, m in items]
        self._send("POST", "message?on_conflict=dedupe_key", "resolution=ignore-duplicates", json=rows)

    def set_status(self, *, session_state: str | None = None, success: bool = False,
                   error: str | None = None) -> None:
        patch: dict = {}
        if session_state:
            patch["session_state"] = session_state
        if success:
            patch["last_success_at"] = datetime.now(timezone.utc).isoformat()
            patch["last_error"] = None
        if error is not None:
            patch["last_error"] = error
        if patch:
            self._send("PATCH", "reader_status?id=eq.1", json=patch)

    # Yêu cầu đăng nhập Zalo: tối đa một hàng (5.1, 5.5, 5.6)
    def show_qr(self, png: bytes) -> None:
        qr = base64.b64encode(png).decode()
        existing = self._send("GET", "zalo_login_request?select=id,qr_image").json()
        if not existing:
            self._send("POST", "zalo_login_request", json={"qr_image": qr})
        elif existing[0]["qr_image"] != qr:
            now = datetime.now(timezone.utc).isoformat()
            self._send("PATCH", f"zalo_login_request?id=eq.{existing[0]['id']}",
                       json={"qr_image": qr, "updated_at": now})

    def clear_qr(self) -> None:
        self._send("DELETE", "zalo_login_request?id=gt.0")
