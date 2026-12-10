"""Kiểm thử tích hợp chạy trên Supabase local (cùng bản CLI với CI), qua REST thật.

Biến môi trường: SUPABASE_URL, SUPABASE_SERVICE_KEY, SUPABASE_ANON_KEY (do
`scripts/integration.sh` đặt từ `supabase status`).
"""

import os

import httpx
import pytest

from zalo_reader.store import SupabaseStore


def _env(name: str) -> str:
    value = os.environ.get(name)
    if not value:
        pytest.skip(f"thiếu {name}; chạy bằng scripts/integration.sh")
    return value


@pytest.fixture(scope="session")
def url() -> str:
    return _env("SUPABASE_URL")


@pytest.fixture(scope="session")
def service_key() -> str:
    return _env("SUPABASE_SERVICE_KEY")


@pytest.fixture(scope="session")
def anon_key() -> str:
    return _env("SUPABASE_ANON_KEY")


@pytest.fixture
def store(url, service_key) -> SupabaseStore:
    s = SupabaseStore(url, service_key)
    admin(url, service_key).delete("/message?id=not.is.null")
    admin(url, service_key).delete("/zalo_login_request?id=not.is.null")
    admin(url, service_key).delete("/ctv?id=not.is.null")
    admin(url, service_key).delete("/zalo_group?id=not.is.null")
    return s


def admin(url: str, service_key: str) -> httpx.Client:
    return httpx.Client(
        base_url=f"{url}/rest/v1",
        headers={"apikey": service_key, "Authorization": f"Bearer {service_key}"},
    )


@pytest.fixture
def rest_admin(url, service_key, store) -> httpx.Client:
    return admin(url, service_key)


@pytest.fixture
def rest_anon(url, anon_key) -> httpx.Client:
    return httpx.Client(
        base_url=f"{url}/rest/v1",
        headers={"apikey": anon_key, "Authorization": f"Bearer {anon_key}"},
    )
