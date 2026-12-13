"""Kiểm thử hợp đồng trên Supabase local qua REST và Auth chuẩn (1.2, 1.3, 1.12, 4.2, 4.3, 5.1, 5.6).

Chạy: `supabase start`, rồi đặt SUPABASE_URL, SUPABASE_SERVICE_KEY, SUPABASE_ANON_KEY.
Không có biến thì bỏ qua.
"""
from __future__ import annotations

import os
import uuid
from datetime import datetime, timezone

import httpx
import pytest

from zalo_reader.domain import RawMessage
from zalo_reader.runner import Runner
from zalo_reader.source import OpenedGroup
from zalo_reader.store import Store

URL = os.environ.get("SUPABASE_URL", "").rstrip("/")
SERVICE = os.environ.get("SUPABASE_SERVICE_KEY", "")
ANON = os.environ.get("SUPABASE_ANON_KEY", "")
pytestmark = pytest.mark.skipif(not (URL and SERVICE and ANON), reason="chưa có Supabase local")


def _ms(n: int) -> int:
    return int(datetime(2026, 12, 13, 8, 0, n, tzinfo=timezone.utc).timestamp() * 1000)


class FakeSource:
    """Chỉ giả lập Zalo (biên ngoài); phần còn lại là Supabase thật."""

    def __init__(self, groups: dict[str, list[RawMessage]]):
        self.groups, self.current, self.logged_in = groups, None, True

    def is_logged_in(self): return self.logged_in
    def qr_png(self): return b"\x89PNG-fake"
    def open_group(self, name):
        if name not in self.groups:
            return OpenedGroup(None, "không tìm thấy nhóm")
        self.current = name
        return OpenedGroup("g" + uuid.uuid5(uuid.NAMESPACE_DNS, name).hex[:8])
    def read_messages(self): return self.groups[self.current]
    def close(self): ...


def raw(n: int, sender: str, name: str, body: str, *, self_msg=False) -> RawMessage:
    return RawMessage(f"bb_msg_id_x@{_ms(n)}_{sender}_c", None, name, "text", body, self_msg)


@pytest.fixture(scope="module")
def rest() -> httpx.Client:
    h = {"apikey": SERVICE, "Authorization": f"Bearer {SERVICE}"}
    return httpx.Client(base_url=f"{URL}/rest/v1", headers=h, timeout=15)


@pytest.fixture(scope="module")
def store() -> Store:
    return Store(URL, SERVICE)


@pytest.fixture(autouse=True)
def clean(rest):
    for t, col in (("message", "id"), ("ctv", "id"), ("zalo_group", "id"), ("zalo_login_request", "id")):
        rest.delete(f"/{t}?{col}=gt.0").raise_for_status()
    yield


def _user(email: str, password: str) -> None:
    r = httpx.post(f"{URL}/auth/v1/admin/users", timeout=15,
                   headers={"apikey": SERVICE, "Authorization": f"Bearer {SERVICE}"},
                   json={"email": email, "password": password, "email_confirm": True})
    assert r.status_code in (200, 201, 422), r.text


def _token(email: str, password: str) -> str:
    r = httpx.post(f"{URL}/auth/v1/token?grant_type=password", timeout=15,
                   headers={"apikey": ANON}, json={"email": email, "password": password})
    r.raise_for_status()
    return r.json()["access_token"]


def _as(token: str) -> httpx.Client:
    return httpx.Client(base_url=f"{URL}/rest/v1", timeout=15,
                        headers={"apikey": ANON, "Authorization": f"Bearer {token}"})


def test_given_one_text_message_when_cycle_runs_twice_then_one_row_without_duplicate(store, rest):
    """1.1, 1.2, 1.3: đọc lại đúng tin đó không tạo trùng."""
    src = FakeSource({"Nhóm A": [raw(1, "111", "An", "báo 2 áo")]})
    runner = Runner(src, store, ("Nhóm A",))
    runner.run_cycle()
    runner.run_cycle()
    rows = rest.get("/message?select=body,ctv(zalo_id)").json()
    assert len(rows) == 1 and rows[0]["body"] == "báo 2 áo" and rows[0]["ctv"]["zalo_id"] == "111"


def test_given_two_identical_messages_same_time_then_two_rows(store, rest):
    """1.2: hai tin giống hệt cùng giờ vẫn là hai hàng."""
    m = raw(2, "111", "An", "ok")
    Runner(FakeSource({"Nhóm A": [m, m]}), store, ("Nhóm A",)).run_cycle()
    assert len(rest.get("/message").json()) == 2


def test_given_own_message_and_unknown_group_then_nothing_stored(store, rest):
    """1.6, 1.12: tin của chính mình và nhóm lạ không được lưu."""
    src = FakeSource({"Nhóm A": [raw(3, "999", "Chủ", "tôi trả lời", self_msg=True)]})
    Runner(src, store, ("Nhóm A", "Nhóm không có")).run_cycle()
    assert rest.get("/message").json() == []


def test_given_ctv_renames_then_same_ctv_with_new_name_across_two_groups(store, rest):
    """1.7, 1.9: một ctv ở hai nhóm, đổi tên thì vẫn một luồng."""
    src = FakeSource({"Nhóm A": [raw(4, "111", "An", "a")], "Nhóm B": [raw(5, "111", "An Mới", "b")]})
    Runner(src, store, ("Nhóm A", "Nhóm B")).run_cycle()
    ctvs = rest.get("/ctv").json()
    assert [c["zalo_name"] for c in ctvs] == ["An Mới"]
    assert len(rest.get("/message").json()) == 2
    assert [r["zalo_name"] for r in rest.get("/ctv_latest").json()] == ["An Mới"]


def test_given_qr_shown_then_cleared_after_login(store, rest):
    """5.1, 5.5, 5.6: tối đa một yêu cầu; đổi mã thì cập nhật; đăng nhập xong thì xoá."""
    store.show_qr(b"qr-1")
    store.show_qr(b"qr-2")
    rows = rest.get("/zalo_login_request").json()
    assert len(rows) == 1
    store.clear_qr()
    assert rest.get("/zalo_login_request").json() == []


def test_given_stranger_or_non_owner_then_no_rows_and_cannot_sign_up(store, rest):
    """4.1–4.3: người lạ, tài khoản khác chủ shop không thấy gì; không tự đăng ký được."""
    Runner(FakeSource({"Nhóm A": [raw(6, "111", "An", "bí mật")]}), store, ("Nhóm A",)).run_cycle()
    store.show_qr(b"qr")

    anon = httpx.Client(base_url=f"{URL}/rest/v1", headers={"apikey": ANON}, timeout=15)
    for t in ("message", "ctv", "zalo_login_request", "ctv_latest"):
        r = anon.get(f"/{t}")
        assert r.status_code in (401, 403) or r.json() == [], t

    pw = "Passw0rd!x"
    other_email = f"other-{uuid.uuid4().hex[:6]}@example.com"
    _user(other_email, pw)
    other = _as(_token(other_email, pw))
    for t in ("message", "ctv", "zalo_group", "zalo_login_request", "reader_status", "ctv_latest"):
        assert other.get(f"/{t}").json() == [], t
    assert other.post("/message", json={"body": "x"}).status_code in (401, 403)

    owner_email = f"owner-{uuid.uuid4().hex[:6]}@example.com"
    _user(owner_email, pw)
    uid = httpx.post(f"{URL}/auth/v1/token?grant_type=password", headers={"apikey": ANON}, timeout=15,
                     json={"email": owner_email, "password": pw}).json()["user"]["id"]
    rest.post("/app_owner", json={"user_id": uid}).raise_for_status()
    try:
        mine = _as(_token(owner_email, pw))
        assert len(mine.get("/message").json()) == 1
        assert len(mine.get("/ctv_latest").json()) == 1
        assert len(mine.get("/zalo_login_request").json()) == 1
    finally:
        rest.delete(f"/app_owner?user_id=eq.{uid}")

    signup = httpx.post(f"{URL}/auth/v1/signup", headers={"apikey": ANON}, timeout=15,
                        json={"email": f"x-{uuid.uuid4().hex[:6]}@example.com", "password": pw})
    assert signup.status_code >= 400
