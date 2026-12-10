"""Kiểm thử bộ đọc trang trên một trang mẫu (R-5), dùng Chromium thật nhưng không chạm Zalo."""

from pathlib import Path

import pytest
from playwright.sync_api import sync_playwright

from zalo_reader import page as zpage
from zalo_reader.domain import Kind

FIXTURE = Path(__file__).parent.parent / "fixtures" / "zalo_chat.html"


class _Web(zpage.ZaloWeb):
    """ZaloWeb dùng trang mẫu thay vì chat.zalo.me."""

    def __init__(self, page):  # noqa: D401 - không gọi __init__ cha: không mở Zalo thật
        self._sel = zpage.load_selectors()
        self._page = page


@pytest.fixture(scope="module")
def web():
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page()
        page.goto(FIXTURE.as_uri())
        yield _Web(page)
        browser.close()


def test_given_chat_page_when_read_then_text_link_image_other_and_self_are_classified(web):
    msgs = web.read_messages()
    assert [(m.kind, m.is_self) for m in msgs] == [
        (Kind.TEXT, False),
        (Kind.TEXT, False),
        (Kind.IMAGE, False),
        (Kind.OTHER, False),
        (Kind.TEXT, True),
    ]  # 1.4, 1.8, 1.12, 1.13
    assert msgs[1].text == "https://shop.example/hang"


def test_given_consecutive_messages_without_name_when_read_then_name_carried_forward(web):
    msgs = web.read_messages()
    assert [m.sender_name for m in msgs[:2]] == ["An", "An"]
    assert msgs[0].sender_zalo_id == "111" and msgs[0].sent_ms == 1_765_000_000_000


def test_given_name_differs_in_case_and_accents_when_open_group_then_right_group_opened(web):
    opened = web.open_group("nhom ctv hang nhat")  # 5.3
    assert opened.found and opened.zalo_id == "g100"


def test_given_two_groups_with_same_normalized_name_when_open_then_refuse(web):
    opened = web.open_group("Trùng Tên")  # 5.8
    assert not opened.found and "trùng" in opened.reason


def test_given_only_private_chat_with_name_when_open_then_refuse(web):
    opened = web.open_group("Chị Lan")  # 5.8
    assert not opened.found and "riêng" in opened.reason


def test_given_unknown_name_when_open_then_not_found(web):
    assert not web.open_group("Không có").found  # 5.3
