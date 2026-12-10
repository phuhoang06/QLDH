from datetime import UTC, datetime

from zalo_reader.domain import Kind, RawMessage, normalize, parse_dom_id

MS = 1_765_000_000_000


def raw(dom_id="bb_msg_id_x@1765000000000_111_g1", text="xin chào", **kw):
    base = dict(
        dom_id=dom_id,
        sender_zalo_id="111",
        sender_name="An",
        kind=Kind.TEXT,
        text=text,
        sent_ms=MS,
        is_self=False,
    )
    base.update(kw)
    return RawMessage(**base)


def test_given_dom_id_when_parse_then_time_and_sender():
    assert parse_dom_id("bb_msg_id_x@1765000000000_111_g1") == (MS, "111")


def test_given_dom_id_without_pattern_when_parse_then_none():
    assert parse_dom_id("bb_msg_id_abc") is None


def test_given_text_message_when_normalize_then_dedupe_key_is_group_slash_message_id():  # 1.2
    [m] = normalize("g1", [raw()])
    assert m.dedupe_key == f"g1/{MS}_111"
    assert m.sent_at == datetime.fromtimestamp(MS / 1000, tz=UTC)
    assert m.body == "xin chào"


def test_given_own_message_when_normalize_then_dropped():  # 1.12
    assert normalize("g1", [raw(is_self=True)]) == []


def test_given_time_before_2020_when_normalize_then_dropped():  # design §6
    assert normalize("g1", [raw(sent_ms=1_500_000_000_000)]) == []
    assert normalize("g1", [raw(sent_ms=None)]) == []


def test_given_non_text_when_normalize_then_body_empty():  # 1.8
    [m] = normalize("g1", [raw(kind=Kind.OTHER, text="tệp.pdf")])
    assert m.kind is Kind.OTHER and m.body == ""


def test_given_link_text_when_normalize_then_kept_as_text():  # 1.13
    [m] = normalize("g1", [raw(text="https://shop.example/hang")])
    assert m.kind is Kind.TEXT and m.body == "https://shop.example/hang"


def test_given_two_identical_messages_without_page_id_when_normalize_then_distinct_keys():  # 1.2
    a = raw(dom_id="bb_msg_id_1")
    b = raw(dom_id="bb_msg_id_2")
    keys = {m.dedupe_key for m in normalize("g1", [a, b])}
    assert len(keys) == 2


def test_given_same_messages_read_twice_when_normalize_then_same_keys():  # 1.2
    msgs = [raw(dom_id="bb_msg_id_1"), raw(dom_id="bb_msg_id_2")]
    assert [m.dedupe_key for m in normalize("g1", msgs)] == [
        m.dedupe_key for m in normalize("g1", msgs)
    ]
