from datetime import UTC, datetime

import pytest

from zalo_reader.domain import Kind, Message
from zalo_reader.store import StoreError

pytestmark = pytest.mark.integration


def msg(key: str, sender="111", name="An", body="chào") -> Message:
    return Message(
        message_id=key, dedupe_key=f"g1/{key}", sender_zalo_id=sender, sender_name=name,
        kind=Kind.TEXT, body=body, sent_at=datetime(2026, 12, 1, tzinfo=UTC),
    )


def write(store, messages, group="Nhóm A"):
    gid = store.upsert_group(group, "g1")
    ctvs = store.upsert_ctvs({m.sender_zalo_id: m.sender_name for m in messages})
    return store.insert_messages(gid, ctvs, messages)


def count(rest_admin, table):
    return len(rest_admin.get(f"/{table}?select=id").json())


def test_given_same_message_written_twice_then_one_row(store, rest_admin):  # 1.2
    assert write(store, [msg("a")]) == 1
    assert write(store, [msg("a")]) == 0
    assert count(rest_admin, "message") == 1


def test_given_two_batches_overlap_then_only_new_rows_added(store, rest_admin):  # 1.2, 1.5
    write(store, [msg("a"), msg("b")])
    assert write(store, [msg("b"), msg("c")]) == 1
    assert count(rest_admin, "message") == 3


def test_given_ctv_renamed_then_one_ctv_with_new_name(store, rest_admin):  # 1.9
    write(store, [msg("a", name="An")])
    write(store, [msg("b", name="An Mới")])
    rows = rest_admin.get("/ctv?select=zalo_id,zalo_name").json()
    assert rows == [{"zalo_id": "111", "zalo_name": "An Mới"}]


def test_given_second_login_request_then_updates_not_duplicates(store, rest_admin):  # 5.1, 5.5
    store.upsert_login_request("QUJD")
    store.upsert_login_request("WFla")
    rows = rest_admin.get("/zalo_login_request?select=qr_image").json()
    assert rows == [{"qr_image": "WFla"}]


def test_given_login_request_when_cleared_then_none_left(store, rest_admin):  # 5.6, Q-SEC-3
    store.upsert_login_request("QUJD")
    store.clear_login_request()
    assert count(rest_admin, "zalo_login_request") == 0


def test_given_status_updates_then_single_row_keeps_other_columns(store, rest_admin):
    store.set_status(session_state="ok", last_success_at="2026-12-01T00:00:00Z")
    store.set_status(last_error="boom")
    rows = rest_admin.get("/reader_status?select=*").json()
    assert len(rows) == 1
    assert rows[0]["session_state"] == "ok" and rows[0]["last_error"] == "boom"
    assert rows[0]["last_success_at"] is not None


def test_given_anon_key_when_write_then_rejected(rest_anon):  # Q-SEC-1: app không ghi được
    r = rest_anon.post("/message", json=[{"dedupe_key": "x"}])
    assert r.status_code in (401, 403)
    r = rest_anon.post("/zalo_login_request", json=[{"qr_image": "x"}])
    assert r.status_code in (401, 403)


def test_given_bad_service_key_when_write_then_store_error(url):
    from zalo_reader.store import SupabaseStore

    with pytest.raises(StoreError):
        SupabaseStore(url, "sai-khoa").upsert_group("x", None)
