# QLDH

Gom tin nhắn cộng tác viên từ nhóm Zalo về một màn hình cho chủ shop. Thiết kế ở [docs/specs](docs/specs/README.md).

| Thư mục | Nội dung |
|---|---|
| `supabase/` | Migration (chỉ tiến tới) và cấu hình Supabase local |
| `reader/` | Zalo Reader (Python, Playwright): đọc Zalo Web, ghi vào Supabase |
| `app/` | Màn hình quản lý (React, Vite) |
| `scripts/` | Công cụ cho CI và dev |

## Chạy cục bộ

```bash
npx supabase@3.5.0 start            # cần Docker; in ra URL và khoá local
cd app && cp .env.example .env.local && npm ci && npm run dev
cd reader && python -m venv .venv && .venv/bin/pip install -e ".[dev]" && playwright install chromium
SUPABASE_URL=... SUPABASE_SERVICE_KEY=... ZALO_GROUP_NAME="Tên nhóm" python -m zalo_reader.cli
```

Kiểm thử: `npm test` (app), `pytest` (reader), `scripts/integration.sh` (tích hợp trên Supabase local, cần Docker). Mọi pull request chạy CI ở [.github/workflows](.github/workflows).
