"""Mọi chỗ chạm vào cấu trúc trang Zalo Web nằm ở đây và trong `selectors.json` (R-5)."""

from __future__ import annotations

import json
import re
import unicodedata
from importlib import resources
from pathlib import Path
from typing import Any

from playwright.sync_api import BrowserContext, Page, sync_playwright

from .domain import Kind, RawMessage, parse_dom_id
from .source import GroupOpened, LoginState

_EXTRACT_JS = """
(sel) => {
  const root = document.querySelector(sel.message_container) || document;
  return Array.from(root.querySelectorAll(sel.message)).map((el) => {
    const nameEl = el.querySelector(sel.sender_name);
    const textEl = el.querySelector(sel.text);
    const imgEl = el.querySelector(sel.image);
    return {
      dom_id: el.id || '',
      sender_name: nameEl ? nameEl.textContent.trim() : '',
      is_self: el.classList.contains(sel.self_class) || !!el.closest('.' + sel.self_class),
      text: textEl ? textEl.innerText.trim() : '',
      image_src: imgEl ? (imgEl.currentSrc || imgEl.src || '') : '',
      has_other: !textEl && !imgEl && el.innerText.trim().length > 0,
    };
  });
}
"""


def load_selectors() -> dict[str, str]:
    return json.loads(resources.files("zalo_reader").joinpath("selectors.json").read_text("utf-8"))


def normalize_name(s: str) -> str:
    """Bỏ dấu, `đ`→`d`, không phân biệt hoa thường, gộp khoảng trắng (design §3.3)."""
    s = s.replace("đ", "d").replace("Đ", "D")
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", s).strip().casefold()


def rows_to_raw(rows: list[dict[str, Any]]) -> list[RawMessage]:
    """Chuyển kết quả đọc trang thành `RawMessage`. Thuần, kiểm thử được không cần trình duyệt."""
    out: list[RawMessage] = []
    last_name: dict[str, str] = {}
    for r in rows:
        parsed = parse_dom_id(r["dom_id"])
        sent_ms, sender = parsed if parsed else (None, "")
        name = r["sender_name"]
        if name:
            last_name[sender] = name  # tin liền nhau cùng người gửi không lặp lại tên
        name = name or last_name.get(sender, "")
        if r["image_src"]:
            kind, text = Kind.IMAGE, ""
        elif r["text"]:
            kind, text = Kind.TEXT, r["text"]  # liên kết cũng là chữ (1.13)
        else:
            kind, text = Kind.OTHER, ""
        out.append(
            RawMessage(
                dom_id=r["dom_id"],
                sender_zalo_id=sender,
                sender_name=name,
                kind=kind,
                text=text,
                sent_ms=sent_ms,
                is_self=bool(r["is_self"]),
                image_src=r["image_src"] or None,
            )
        )
    return out


class ZaloWeb:
    """Điều khiển Zalo Web bằng Playwright. Chỉ đọc, không bấm vào tin."""

    def __init__(self, profile_dir: Path, headless: bool = True) -> None:
        self._sel = load_selectors()
        self._pw = sync_playwright().start()
        self._ctx: BrowserContext = self._pw.chromium.launch_persistent_context(
            str(profile_dir), headless=headless
        )
        self._page: Page = self._ctx.pages[0] if self._ctx.pages else self._ctx.new_page()
        self._page.goto(self._sel["url"])

    def close(self) -> None:
        self._ctx.close()
        self._pw.stop()

    # --- đăng nhập ---------------------------------------------------------------
    def login_state(self) -> LoginState:
        if self._page.locator(self._sel["logged_in"]).count() > 0:
            return LoginState.OK
        if self._page.locator(self._sel["qr"]).count() > 0:
            return LoginState.NEED_QR
        return LoginState.LOADING

    def capture_qr(self) -> bytes | None:
        qr = self._page.locator(self._sel["qr"]).first
        if qr.count() == 0:
            return None
        return qr.screenshot(type="png")

    # --- nhóm --------------------------------------------------------------------
    def open_group(self, name: str) -> GroupOpened:
        target = normalize_name(name)
        items = self._page.locator(self._sel["conversation_item"])
        hits: list[tuple[str, str]] = []  # (zalo_id, tên)
        for i in range(items.count()):
            item = items.nth(i)
            title = item.locator(self._sel["conversation_title"]).first.inner_text()
            if normalize_name(title) == target:
                hits.append((item.get_attribute(self._sel["conversation_id_attr"]) or "", title))
        groups = [h for h in hits if h[0].startswith("g")]
        if len(groups) > 1:
            return GroupOpened(False, reason="nhiều nhóm trùng tên")
        if not groups:
            reason = "chỉ khớp trò chuyện riêng" if hits else "không thấy trong danh sách hội thoại"
            return GroupOpened(False, reason=reason)
        zalo_id = groups[0][0]
        self._page.locator(
            f"{self._sel['conversation_item']}[{self._sel['conversation_id_attr']}='{zalo_id}']"
        ).first.click()
        self._page.locator(self._sel["message_container"]).wait_for(timeout=10_000)
        return GroupOpened(True, zalo_id=zalo_id)

    def read_messages(self) -> list[RawMessage]:
        return rows_to_raw(self._page.evaluate(_EXTRACT_JS, self._sel))
