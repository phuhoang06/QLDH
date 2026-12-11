# Ghi chú triển khai: CI/CD, máy chủ, host

Ghi lại những gì đã biết khi đưa `ctv-messages` lên chạy thật. Các bước thiết lập từng lần nằm ở [deploy/README.md](../../deploy/README.md); quyết định gốc ở [ADR 0004](decisions/0004-reader-chay-tren-may-chu-ubuntu-khong-man-hinh.md) và [ADR 0005](decisions/0005-host-tren-may-chu-qua-cloudflare-tunnel-va-gitlab-runner.md). File này chỉ ghi thêm những điều dễ vấp.

## 1. Bức tranh chung

```
GitLab (gitlab.com)
  │ push / merge vào main
  ├─ Runner dùng chung (SaaS)  → test, build, migrate, quét gói
  └─ Runner riêng "phuhoangserver" (tag qldhv2) → integration, deploy:app
                                      │
Máy chủ Ubuntu (Docker, cloudflared)  ▼
  ├─ container app (nginx) nghe 127.0.0.1:3003
  ├─ dịch vụ systemd zalo-reader (Playwright + Chromium)
  └─ cloudflared ── Cloudflare Tunnel ── qldhv2.musongoku.id.vn
Supabase (đám mây): Postgres, Auth, Storage, Realtime
```

- Ứng dụng React được dựng thành tệp tĩnh rồi đóng vào ảnh nginx. Không có máy chủ ứng dụng riêng; mọi dữ liệu đi thẳng từ trình duyệt tới Supabase qua khoá công khai và RLS.
- `reader` là tiến trình riêng trên máy chủ, giữ khoá dịch vụ (`service_role`), ghi vào Supabase. Khoá này không bao giờ vào GitLab hay gói ứng dụng.

## 2. Pipeline (`.gitlab-ci.yml`)

| Giai đoạn | Job | Khi nào chạy | Runner |
|---|---|---|---|
| test | `app`, `reader`, `secrets:repo`, `secrets:bundle` | mọi pipeline | dùng chung |
| test | `migrations:check` | chỉ MR | dùng chung |
| integration | `integration` | mọi pipeline | **riêng, tag `qldhv2`** |
| migrate | `variables:check` | chỉ `main`, trước `migrate` | dùng chung |
| migrate | `migrate:production` | chỉ `main`, `resource_group: production` | dùng chung |
| build | `build:app:production` | chỉ `main` | dùng chung |
| deploy | `deploy:app` | chỉ `main` | **riêng, tag `qldhv2`** |

Điểm cần nhớ:

- **`integration` bắt buộc chạy trên Runner riêng.** Nó khởi động Supabase local bằng Docker; Runner dùng chung của GitLab không có Docker daemon (lỗi "Cannot connect to the Docker daemon").
- Runner riêng cần được **bật cho dự án** (Settings → CI/CD → Runners), nếu không job bị treo ở pending.
- Job chạy trong ảnh `python:3.13-bookworm`, nên Docker CLI tải bản tĩnh 27.5.1. Bản `docker.io` của apt (20.10) quá cũ so với Docker 29 trên máy chủ.
- Supabase CLI được ghim trong `supabase/CLI_VERSION` (3.5.0); mọi nơi (máy dev, CI) đọc từ file này.
- **Migration forward-only**: `migrate:production` không thể hoàn tác. Vì vậy `variables:check` chạy trước và chặn mọi thứ nếu biến sai.

### `variables:check`

Chạy `scripts/check_ci_variables.py` rồi `supabase link` và `supabase db push --remote --dry-run`. Script kiểm tra, không in giá trị nào:

1. Đủ năm biến và đúng dạng.
2. URL khớp mã dự án; khoá `VITE_SUPABASE_ANON_KEY` không phải khoá dịch vụ.
3. Token và mã dự án được Supabase chấp nhận (chỉ gọi đọc).
4. URL và khoá công khai được chấp nhận.
5. **Đăng ký công khai trên Supabase thật phải đã tắt** (`disable_signup`). Bản local tắt qua `config.jsonc`; bản thật phải tắt tay trong dashboard.

Bước `--dry-run` mới kiểm chứng mật khẩu cơ sở dữ liệu.

### Supabase CLI 3.5.0: cờ `--remote`

`supabase db push` mặc định nhắm DB **local**. Muốn đẩy lên dự án đã `link` phải thêm `--remote`; thiếu cờ thì CLI báo "`--password` only applies to a linked project". Ngoài ra `supabase link` bỏ qua `--password`, nên mật khẩu chỉ có tác dụng ở lệnh `db push`.

## 3. Biến CI/CD

Năm biến, đặt ở Settings → CI/CD → Variables. Ba biến bí mật (token, mật khẩu DB, mã dự án) để **Protected + Masked**; hai biến `VITE_*` công khai trong gói ứng dụng nhưng vẫn để Masked cũng được.

- **Protected** nghĩa là chỉ nhánh/tag được bảo vệ (ở đây là `main`) mới nhận biến. Pipeline MR không thấy chúng, nên `variables:check` và `migrate` chỉ có trên `main`.
- Khoá dịch vụ **không** đặt trong GitLab; chỉ nằm ở `/etc/zalo-reader/env` trên máy chủ.
- Cách biết biến "đã nhận và đúng chưa": đọc kết quả `variables:check` ("Biến CI/CD đạt."), không cần in giá trị.

## 4. Máy chủ

- Ubuntu, 8 CPU, khoảng 30 GB RAM, Docker 29.x. Tài khoản vận hành thuộc nhóm `docker`.
- Máy chủ **dùng chung với các dự án khác** (ứng dụng v1, Postgres, bộ giám sát, chatbot...). Trước khi chọn cổng, kiểm tra bằng `ss -ltn`. Cổng của dự án này: **3003** (app, chỉ `127.0.0.1`).
- Runner GitLab chạy trong container `gitlab-runner`, executor Docker, `network_mode=host`, gắn `/var/run/docker.sock`. Nhờ đó job `deploy:app` điều khiển Docker của máy chủ. Quyền này tương đương root trên máy chủ ([R-10](risks.md)).
- Các dự án khác triển khai cùng kiểu: job chạy qua `docker.sock`, build trong `/builds/...` hoặc `~/projects/*`.

### Rủi ro của `integration` trên máy chủ thật

Supabase local chạy với host network nên mở các cổng 54321 đến 54324 trên mọi giao diện (Postgres mật khẩu mặc định, Studio không xác thực) trong khoảng 3 phút mỗi lần chạy. Cần:

- Tường lửa chặn các cổng này từ bên ngoài.
- Không để hai job `integration` chạy cùng lúc (trùng cổng). Runner đang `concurrent = 2`; cân nhắc `resource_group` cho job này.

## 5. Host: Cloudflare Tunnel

- `cloudflared` chạy như dịch vụ hệ thống, sẵn trên máy chủ cho các dự án khác.
- Dự án này cần thêm một ingress: `qldhv2.musongoku.id.vn → http://localhost:3003` (mẫu ở [deploy/cloudflared/config.yml.example](../../deploy/cloudflared/config.yml.example)). Phải **thêm vào cấu hình đang chạy**, không thay cả file, kẻo làm hỏng các tên miền khác.
- Container chỉ nghe `127.0.0.1`, nên mọi truy cập từ ngoài đều phải đi qua Tunnel.

## 6. `deploy:app`

`deploy/deploy-app.sh`: dựng ảnh từ `dist` đã quét, chạy container mới ở `127.0.0.1:3003`, kiểm tra sức khoẻ; nếu không khoẻ thì quay lại ảnh trước. Container cũ chỉ bị thay sau khi có ảnh mới.

## 7. Reader trên máy chủ

- Cài bằng `sudo deploy/reader/install.sh`: tạo tài khoản `zalo-reader`, dịch vụ systemd, `/etc/zalo-reader/env` (chỉ `zalo-reader` và root đọc được), hồ sơ trình duyệt ở `/var/lib/zalo-reader/profile`.
- Hồ sơ trình duyệt giữ phiên Zalo; mất hồ sơ thì phải quét lại Mã QR trên màn hình quản lý.
- Quan sát: `journalctl -u zalo-reader -f` (log JSON có `trace_id`), số đo OTel qua `OTEL_EXPORTER_OTLP_ENDPOINT`.

## 8. SSH tới máy chủ từ máy Windows

SSH đi qua Cloudflare, nên cần `cloudflared` làm `ProxyCommand` (trên Windows nằm ở `C:\Program Files (x86)\cloudflared`, không có trong PATH của Git Bash). Khoá `~/.ssh/id_ed25519`. Khi kiểm tra máy chủ chỉ dùng lệnh đọc; không cài hay đổi gì nếu chưa được đồng ý.

## 9. Môi trường dev trên Windows

- Node ở `C:\Program Files\nodejs`, Docker Desktop ở `...\AppData\Local\Programs\DockerDesktop\resources\bin`; cả hai không có trong PATH của Git Bash, phải gọi bằng đường dẫn đầy đủ hoặc thêm vào PATH.
- `app/.prettierrc.json` bắt buộc có (không dấu chấm phẩy, nháy đơn, rộng 100); thiếu thì prettier viết lại toàn bộ mã nguồn.
- Git trên Windows làm mất quyền thực thi của `.sh`; dùng `git update-index --chmod=+x`.
- Script in tiếng Việt ra console Windows cần `sys.stdout.reconfigure(encoding="utf-8")`.
- Kiểm thử tích hợp cục bộ: `scripts/integration.sh` (cần Docker đang chạy).

## 10. Chưa kiểm chứng trên môi trường thật

- Selector thật của Zalo Web, chế độ headless và tải ảnh (R-8, R-11).
- Ingress Cloudflare cho `qldhv2.musongoku.id.vn`.
- Cài `reader` bằng systemd trên máy chủ.
- `deploy:app` và `migrate:production` chưa từng chạy xong.
- Mật khẩu cơ sở dữ liệu (chỉ biết sau khi dry-run chạy được).
- Cờ `--remote` của `db push` (lấy từ thông báo của CLI, chưa chạy thử).
