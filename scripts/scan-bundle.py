#!/usr/bin/env python3
"""Quét gói đã dựng tìm khoá bí mật (Q-SEC-2). Thoát mã 1 nếu thấy khoá dịch vụ.

Dùng: scan-bundle.py <thư mục dist>
"""

from __future__ import annotations

import base64
import json
import re
import sys
from pathlib import Path

JWT_RE = re.compile(r"eyJ[A-Za-z0-9_-]{5,}\.eyJ[A-Za-z0-9_-]{5,}\.[A-Za-z0-9_-]{5,}")
SECRET_RE = re.compile(r"service_role|SERVICE_KEY|SERVICE_ROLE|sb_secret_[A-Za-z0-9_-]+")


def jwt_role(token: str) -> str | None:
    payload = token.split(".")[1]
    try:
        data = json.loads(base64.urlsafe_b64decode(payload + "=" * (-len(payload) % 4)))
    except (ValueError, json.JSONDecodeError):
        return None
    return data.get("role") if isinstance(data, dict) else None


def scan(root: Path) -> list[str]:
    problems: list[str] = []
    for f in sorted(p for p in root.rglob("*") if p.is_file()):
        text = f.read_text("utf-8", errors="ignore")
        for tok in JWT_RE.findall(text):
            if jwt_role(tok) == "service_role":
                problems.append(f"{f}: JWT có role service_role")
        for m in SECRET_RE.finditer(text):
            problems.append(f"{f}: chuỗi nghi là khoá dịch vụ ({m.group(0)[:20]})")
    return problems


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    problems = scan(Path(argv[1]))
    for p in problems:
        print(f"::error::{p}")
    print("Không thấy khoá bí mật trong gói." if not problems else f"{len(problems)} vấn đề.")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
