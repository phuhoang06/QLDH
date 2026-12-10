import base64

from zalo_reader.domain import Kind, RawMessage
from zalo_reader.runner import Runner
from zalo_reader.source import GroupOpened, LoginState

from .fakes import FakeSource, FakeStore


def text_raw(i, name="An", zalo_id="111", **kw):
    base = dict(
        dom_id=f"bb_msg_id_x@{1765000000000 + i}_{zalo_id}_g1",
        sender_zalo_id=zalo_id,
        sender_name=name,
        kind=Kind.TEXT,
        text=f"tin {i}",
        sent_ms=1765000000000 + i,
        is_self=False,
    )
    base.update(kw)
    return RawMessage(**base)


def make():
    src, store = FakeSource(), FakeStore()
    return src, store, Runner(src, store, "Nhóm A")


def test_given_new_text_when_step_then_one_message_stored():  # 1.1, 1.3
    src, store, runner = make()
    src.messages = [text_raw(1)]
    result = runner.step()
    assert (result.read, result.stored) == (1, 1)
    assert len(store.messages) == 1 and store.ctvs == {"111": "An"}
    assert store.status["session_state"] == "ok" and store.status["last_error"] is None


def test_given_same_message_read_twice_when_step_then_still_one_row():  # 1.2
    src, store, runner = make()
    src.messages = [text_raw(1)]
    runner.step()
    assert runner.step().stored == 0
    assert len(store.messages) == 1


def test_given_ctv_renamed_when_step_then_name_updated_same_ctv():  # 1.9
    src, store, runner = make()
    src.messages = [text_raw(1, name="An")]
    runner.step()
    src.messages = [text_raw(1, name="An"), text_raw(2, name="An Mới")]
    runner.step()
    assert store.ctvs == {"111": "An Mới"}


def test_given_own_message_when_step_then_not_stored():  # 1.12
    src, store, runner = make()
    src.messages = [text_raw(1, is_self=True)]
    runner.step()
    assert store.messages == {}


def test_given_group_not_found_when_step_then_nothing_stored_and_no_crash():  # 5.3
    src, store, runner = make()
    src.group = GroupOpened(False, reason="không thấy")
    assert runner.step().stored == 0


def test_given_need_qr_when_step_then_login_request_has_qr_and_state_need_qr():  # 5.1, 3.3
    src, store, runner = make()
    src.state = LoginState.NEED_QR
    runner.step()
    assert base64.b64decode(store.login_request) == b"png-1"
    assert store.status["session_state"] == "need_qr"


def test_given_qr_changed_when_step_then_login_request_updated():  # 5.5
    src, store, runner = make()
    src.state = LoginState.NEED_QR
    runner.step()
    src.qr = b"png-2"
    runner.step()
    assert base64.b64decode(store.login_request) == b"png-2"


def test_given_qr_scanned_when_step_then_request_cleared_and_reading_starts():  # 5.2, 5.6
    src, store, runner = make()
    src.state = LoginState.NEED_QR
    runner.step()
    src.state = LoginState.OK
    src.messages = [text_raw(1)]
    result = runner.step()
    assert store.login_request is None and result.stored == 1
    assert store.status["session_state"] == "ok"


def test_given_page_still_loading_when_step_then_nothing_changes():
    src, store, runner = make()
    src.state = LoginState.LOADING
    runner.step()
    assert store.status == {} and store.login_request is None
