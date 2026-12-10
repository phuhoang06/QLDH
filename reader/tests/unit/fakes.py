from zalo_reader.domain import Message, RawMessage
from zalo_reader.source import GroupOpened, LoginState


class FakeSource:
    def __init__(self):
        self.state = LoginState.OK
        self.qr = b"png-1"
        self.group = GroupOpened(True, zalo_id="g1")
        self.messages: list[RawMessage] = []

    def login_state(self):
        return self.state

    def capture_qr(self):
        return self.qr

    def open_group(self, name):
        return self.group

    def read_messages(self):
        return list(self.messages)


class FakeStore:
    """Cùng bề mặt với SupabaseStore; giữ dữ liệu trong bộ nhớ."""

    def __init__(self):
        self.ctvs: dict[str, str] = {}
        self.messages: dict[str, Message] = {}
        self.login_request: str | None = None
        self.status: dict = {}
        self.groups: dict[str, str] = {}

    def upsert_group(self, name, zalo_id):
        return self.groups.setdefault(name, f"grp-{len(self.groups) + 1}")

    def upsert_ctvs(self, names):
        for z, n in names.items():
            self.ctvs[z] = n
        return {z: f"ctv-{z}" for z in names}

    def insert_messages(self, group_id, ctv_ids, messages):
        new = [m for m in messages if m.dedupe_key not in self.messages]
        for m in new:
            self.messages[m.dedupe_key] = m
        return len(new)

    def set_status(self, **fields):
        self.status.update(fields)

    def upsert_login_request(self, qr):
        self.login_request = qr

    def clear_login_request(self):
        self.login_request = None
