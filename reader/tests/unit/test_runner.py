from zalo_reader.domain import RawMessage
from zalo_reader.runner import Runner
from zalo_reader.source import OpenedGroup

TS = 1765600000000


class FakeSource:
    def __init__(self, groups, logged_in_after=0):
        self.groups = groups  # tên -> (zalo_id | None, [RawMessage])
        self.current = None
        self.checks, self.logged_in_after = 0, logged_in_after
        self.qr_calls = 0

    def is_logged_in(self):
        self.checks += 1
        return self.checks > self.logged_in_after

    def qr_png(self):
        self.qr_calls += 1
        return b"qr%d" % self.qr_calls

    def open_group(self, name):
        zid, _ = self.groups.get(name, (None, []))
        self.current = name
        return OpenedGroup(zid, "" if zid else "không thấy")

    def read_messages(self):
        return self.groups[self.current][1]

    def close(self):
        pass


class FakeStore:
    def __init__(self):
        self.groups, self.ctvs, self.msgs, self.status = {}, {}, [], []
        self.qr, self.cleared = [], 0

    def upsert_group(self, name, zid):
        return self.groups.setdefault(zid, len(self.groups) + 1)

    def upsert_ctv(self, zid, name):
        self.ctvs[zid] = name
        return list(self.ctvs).index(zid) + 1

    def insert_messages(self, gid, gzid, items):
        self.msgs += [(gid, c, m.zalo_message_id, m.body) for c, m in items]

    def set_status(self, **kw):
        self.status.append(kw)

    def show_qr(self, png):
        self.qr.append(png)

    def clear_qr(self):
        self.cleared += 1


def msg(sender="111", body="hi", ts=TS, self_=False, name="An"):
    return RawMessage(f"bb_msg_id_x@{ts}_{sender}_g1", None, name, "text", body, self_)


def run(source, groups=("A",)):
    store = FakeStore()
    r = Runner(source, store, groups, sleep=lambda s: None)
    return r, store


def test_given_new_text_message_when_cycle_then_one_message_with_ctv():  # 1.1, 1.3
    r, store = run(FakeSource({"A": ("g1", [msg()])}))
    assert r.run_cycle() == 1
    assert store.msgs == [(1, 1, f"{TS}_111", "hi")] and store.ctvs == {"111": "An"}


def test_given_own_message_when_cycle_then_not_stored():  # 1.12
    r, store = run(FakeSource({"A": ("g1", [msg(self_=True)])}))
    assert r.run_cycle() == 0 and store.msgs == []


def test_given_unknown_group_when_cycle_then_other_groups_still_read():  # 5.3
    r, store = run(FakeSource({"B": ("g2", [msg()])}), groups=("A", "B"))
    assert r.run_cycle() == 1 and list(store.groups) == ["g2"]


def test_given_ctv_in_two_groups_when_cycle_then_one_ctv_two_groups():  # 1.7
    src = FakeSource({"A": ("g1", [msg()]), "B": ("g2", [msg(ts=TS + 1)])})
    r, store = run(src, groups=("A", "B"))
    r.run_cycle()
    assert len(store.ctvs) == 1 and {m[0] for m in store.msgs} == {1, 2}


def test_given_no_session_when_cycle_then_qr_shown_then_cleared_after_login():  # 5.1, 5.6
    r, store = run(FakeSource({"A": ("g1", [msg()])}, logged_in_after=3))
    r.run_cycle()
    assert store.qr and store.cleared == 1
    assert store.status[0] == {"session_state": "need_qr"}
    assert {"session_state": "ok"} in store.status


def test_given_logged_in_when_cycle_then_no_qr_request_and_success_recorded():  # 3.1
    r, store = run(FakeSource({"A": ("g1", [])}))
    r.run_cycle()
    assert store.qr == [] and store.status[-1]["success"] is True
