import json
from datetime import datetime, timezone

import httpx

from zalo_reader.domain import Message
from zalo_reader.store import Store


def make(handler):
    return Store("http://x", "svc", httpx.Client(transport=httpx.MockTransport(handler)))


def test_given_messages_when_inserted_then_on_conflict_ignores_duplicates():  # 1.2
    seen = {}

    def handler(req):
        seen["url"], seen["prefer"], seen["body"] = str(req.url), req.headers["prefer"], json.loads(req.content)
        return httpx.Response(201)

    m = Message("5_6", "6", "An", "text", "hi", datetime(2025, 1, 1, tzinfo=timezone.utc))
    make(handler).insert_messages(1, "g1", [(2, m)])
    assert "on_conflict=dedupe_key" in seen["url"]
    assert seen["prefer"] == "resolution=ignore-duplicates"
    assert seen["body"][0]["dedupe_key"] == "g1/5_6" and seen["body"][0]["ctv_id"] == 2


def test_given_existing_request_when_same_qr_then_no_write_and_new_qr_patches():  # 5.5
    calls = []

    def handler(req):
        calls.append(req.method)
        if req.method == "GET":
            return httpx.Response(200, json=[{"id": 7, "qr_image": "cXI="}])
        return httpx.Response(204)

    s = make(handler)
    s.show_qr(b"qr")
    assert calls == ["GET"]
    s.show_qr(b"other")
    assert calls == ["GET", "GET", "PATCH"]
