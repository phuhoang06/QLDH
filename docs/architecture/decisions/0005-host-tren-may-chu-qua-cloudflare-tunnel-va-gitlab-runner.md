# 0005. Host ứng dụng trên máy chủ qua Cloudflare Tunnel, CI/CD bằng GitLab Runner

- Trạng thái: Đã chấp nhận
- Ngày: 2026-12-10
- Thay thế: quyết định ban đầu dùng GitHub Pages và GitHub Actions

## Bối cảnh

Mã nguồn nằm trên GitLab. Đã có máy chủ Ubuntu chạy `reader` ([ADR 0004](0004-reader-chay-tren-may-chu-ubuntu-khong-man-hinh.md)). Chủ shop sở hữu tên miền `musongoku.id.vn` và muốn dùng tên phụ `qldhv2`.

## Các lựa chọn

1. **Máy chủ Ubuntu sẵn có**: container Docker phát qua Cloudflare Tunnel, CI/CD bằng GitLab Runner trên chính máy này.
2. Giữ GitHub Pages và GitHub Actions (quyết định ban đầu): mã nguồn đã nằm trên GitLab nên phải đồng bộ qua lại hai nơi, và không dùng được tên miền của chủ shop mà vẫn giữ HTTPS đơn giản.
3. Thuê dịch vụ host riêng: tốn thêm chi phí và thêm một nơi giữ bí mật, trong khi đã có máy chủ.

## Quyết định

Chọn **1**.

- **Không dùng GitHub Pages** và GitHub Actions nữa.
- **CI/CD**: GitLab CI/CD. GitLab Runner cài trên máy chủ Ubuntu; job triển khai chạy tại đây.
- **Host**: job triển khai trên Runner dựng ảnh Docker chứa gói tĩnh của `app` (kèm máy chủ web) và chạy container, công bố ra **cổng 3003** của máy chủ. **Cloudflare Tunnel** (`cloudflared`) trỏ `qldhv2.musongoku.id.vn` tới `http://localhost:3003`; không mở cổng vào từ Internet (3003 chỉ nghe trên `127.0.0.1`).
- **Tên miền**: `qldhv2.musongoku.id.vn` (miền chính `musongoku.id.vn`), DNS do Cloudflare quản lý.

## Hệ quả

- HTTPS do Cloudflare kết thúc ở rìa; chỉ cần `cloudflared` chạy như dịch vụ hệ thống tự bật lại.
- Một máy chủ giữ nhiều vai (`reader`, phát `app`, Runner, tunnel): sự cố máy chủ ảnh hưởng cả tin lẫn giao diện ([R-4](../risks.md)).
- Runner nằm chung máy với phiên Zalo và khoá của `reader`: cần cách ly quyền ([R-10](../risks.md)).
- Bí mật CI lưu trong biến CI/CD của GitLab (masked, protected), không còn trong GitHub.
- Mã ứng dụng vẫn công khai tại tên miền; bảo vệ dữ liệu vẫn nhờ quy tắc truy cập theo hàng ([R-2](../risks.md)).
- Docker phải cài trên máy chủ; tài khoản chạy Runner trong nhóm `docker` tương đương quyền root, nên càng cần cách ly (R-10). Container tự bật lại (`restart: unless-stopped`).
- Cần thêm tệp `.gitlab-ci.yml` thay cho quy trình GitHub Actions (task C1–C3).
