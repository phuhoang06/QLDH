from zalo_reader.domain import RawMessage, dedupe_key, normalize, normalize_name

TS = 1765600000000  # 2025-12


def raw(dom="bb_msg_id_x@%d_111_g1" % TS, kind="text", body="hi", self_=False, name="An"):
    return RawMessage(dom, None, name, kind, body, self_)


def test_given_accents_when_normalized_then_matches_plain_form():
    assert normalize_name("  Nhóm  ĐẶT Hàng ") == "nhom dat hang"


def test_given_text_message_when_normalized_then_sender_and_time_from_id():
    msgs, skipped = normalize([raw()])
    assert skipped == []
    assert msgs[0].zalo_message_id == f"{TS}_111" and msgs[0].body == "hi"


def test_given_own_message_when_normalized_then_dropped():  # 1.12
    assert normalize([raw(self_=True)])[0] == []


def test_given_unreadable_time_when_normalized_then_skipped_with_reason():
    msgs, skipped = normalize([raw(dom="bb_msg_id_nothing")])
    assert msgs == [] and len(skipped) == 1


def test_given_non_text_kind_when_normalized_then_body_empty():  # 1.8
    msgs, _ = normalize([raw(kind="file", body="a.pdf")])
    assert msgs[0].kind == "file" and msgs[0].body == ""


def test_given_two_identical_messages_when_normalized_then_distinct_ids():  # 1.2
    msgs, _ = normalize([raw(), raw()])
    assert len({m.zalo_message_id for m in msgs}) == 2


def test_dedupe_key_joins_group_and_message():
    assert dedupe_key("g1", "5_6") == "g1/5_6"
