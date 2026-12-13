"""Chỗ duy nhất chạm vào cấu trúc trang Zalo Web (Playwright).

Bộ chọn nằm trong selectors.json; khi Zalo đổi giao diện chỉ sửa tệp đó.
Các bộ chọn chưa được kiểm chứng trên Zalo Web thật (xem tasks.md, "Thử trước khi làm").
"""
from __future__ import annotations

import json
from importlib import resources

from playwright.sync_api import Page, sync_playwright

from .domain import RawMessage, normalize_name
from .source import OpenedGroup

_JS_READ = """
([sel, senderSel, selfClass, textSel, kinds]) => {
  return Array.from(document.querySelectorAll(sel)).map(el => {
    const q = (s) => el.querySelector(s);
    let kind = 'text';
    for (const [k, s] of Object.entries(kinds)) { if (q(s)) { kind = k; break; } }
    const sender = q(senderSel);
    const text = q(textSel);
    return {
      dom_id: el.id || '',
      sender_name: sender ? sender.textContent.trim() : '',
      kind: (kind === 'text' && !text) ? 'other' : kind,
      body: text ? text.innerText.trim() : '',
      is_self: el.classList.contains(selfClass) || !!el.closest('.' + selfClass),
    };
  });
}
"""


def load_selectors() -> dict:
    return json.loads(resources.files("zalo_reader").joinpath("selectors.json").read_text("utf-8"))


class ZaloWebSource:
    def __init__(self, profile_dir: str, headless: bool = True):
        self.sel = load_selectors()
        self._pw = sync_playwright().start()
        # Hồ sơ trình duyệt bền giữ Phiên Zalo; thư mục này là bí mật (Q-SEC-2).
        self._ctx = self._pw.chromium.launch_persistent_context(profile_dir, headless=headless)
        self._page: Page = self._ctx.pages[0] if self._ctx.pages else self._ctx.new_page()
        self._page.goto(self.sel["url"])

    def is_logged_in(self) -> bool:
        return self._page.locator(self.sel["logged_in"]).count() > 0

    def qr_png(self) -> bytes | None:
        loc = self._page.locator(self.sel["login_qr"]).first
        try:
            loc.wait_for(state="visible", timeout=3000)
            return loc.screenshot()
        except Exception:
            return None

    def open_group(self, name: str) -> OpenedGroup:
        sel, wanted = self.sel, normalize_name(name)
        matches = self._find_conversations(wanted)
        if not matches:
            search = self._page.locator(sel["search_input"])
            if search.count():
                search.fill(name)
                self._page.wait_for_timeout(800)
                matches = self._find_conversations(wanted)
        if not matches:
            return OpenedGroup(None, "không tìm thấy nhóm (hoặc chỉ tên gần giống)")
        if len(matches) > 1:
            return OpenedGroup(None, "tên khớp nhiều hội thoại")
        conv_id, item = matches[0]
        if not conv_id.startswith("g"):
            return OpenedGroup(None, "khớp một trò chuyện riêng, không phải nhóm")
        item.click()
        self._page.locator(sel["message_container"]).wait_for(timeout=10000)
        self._page.wait_for_timeout(500)
        return OpenedGroup(conv_id)

    def _find_conversations(self, wanted: str) -> list:
        out = []
        for item in self._page.locator(self.sel["conversation_item"]).all():
            title = item.locator(self.sel["conversation_title"]).first.text_content() or ""
            if normalize_name(title) == wanted:
                out.append((item.get_attribute(self.sel["conversation_id_attr"]) or "", item))
        return out

    def read_messages(self) -> list[RawMessage]:
        s = self.sel
        rows = self._page.evaluate(
            _JS_READ, [s["message"], s["sender_name"], s["self_class"], s["text"], s["kinds"]])
        return [RawMessage(r["dom_id"], None, r["sender_name"], r["kind"], r["body"], r["is_self"])
                for r in rows]

    def close(self) -> None:
        self._ctx.close()
        self._pw.stop()
