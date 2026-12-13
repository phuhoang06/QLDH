# Kiến trúc QLDH

Dành cho người làm việc xuyên các capability. Theo thứ tự arc42. Thiết kế chi tiết của từng capability nằm ở `2.design.md` của nó.

## 1. Mục tiêu và yêu cầu

Xem [bản đồ sản phẩm](../specs/README.md). Hiện có một capability: [ctv-messages](../specs/ctv-messages/1.requirements.md).

## 2. Ràng buộc

- Ứng dụng web là gói tĩnh, đóng gói thành container Docker chạy trên máy chủ Ubuntu (cổng 3003), phát ra ngoài qua Cloudflare Tunnel tại `https://qldhv2.musongoku.id.vn` ([ADR 0005](decisions/0005-host-tren-may-chu-qua-cloudflare-tunnel-va-gitlab-runner.md)); không dùng GitHub Pages.
- Mã nguồn và CI/CD nằm trên GitLab. Runner riêng trên máy chủ Ubuntu chỉ chạy job triển khai `app`; kiểm thử chạy trên Runner dùng chung của GitLab ([R-10](risks.md)).
- Supabase local chỉ dùng để kiểm thử (máy dev và Runner dùng chung). Khi chạy thật, `reader` và `app` nối tới Supabase thật bằng địa chỉ và khoá lấy từ biến môi trường; máy chủ không chạy Supabase local.
- Zalo Reader chạy trên máy chủ Ubuntu không có desktop ([ADR 0004](decisions/0004-reader-chay-tren-may-chu-ubuntu-khong-man-hinh.md)).
- Cơ sở dữ liệu là Supabase.
- Nguồn tin là các nhóm Zalo chủ shop chọn, không có cách đọc chính thức; đọc qua Zalo Web ([ADR 0001](decisions/0001-doc-zalo-bang-playwright-tren-zalo-web.md), [R-1](risks.md)).
- Cấu hình và khoá lấy từ biến môi trường, không đặt trong repo.
- Có một ứng dụng tham khảo đã chạy cho việc đọc Zalo Web ([vungdv/coco](https://github.com/vungdv/coco/tree/main/apps/zalo-order-assistant/src/zalo_order_assistant/zalo_reader)); những điểm lấy theo và khác biệt ở [ctv-messages/2.design.md §3.3](../specs/ctv-messages/2.design.md#33-tham-khảo-ứng-dụng-đã-chạy).

## 3. Bối cảnh

Ba thành phần chính:

- **Zalo Reader**: dùng Playwright mở Zalo Web, lấy mã QR đăng nhập gửi lên màn hình quản lý để chủ shop quét, rồi đọc tin nhắn từ các nhóm Zalo trong danh sách cấu hình và lưu vào cơ sở dữ liệu.
- **Cơ sở dữ liệu**: Supabase.
- **Màn hình quản lý**: ứng dụng ReactJS phát từ máy chủ Ubuntu qua Cloudflare Tunnel, hiển thị các luồng của ctv cho chủ shop.

Sơ đồ ngữ cảnh và các khối: [ctv-messages/2.design.md](../specs/ctv-messages/2.design.md).

## 5. Các khối

Zalo Reader và Màn hình quản lý không gọi nhau; chúng chỉ gặp nhau qua cơ sở dữ liệu. Chi tiết ở [ctv-messages/2.design.md §2](../specs/ctv-messages/2.design.md#2-các-khối-c4-mức-2).

## 7. Triển khai

Một máy chủ Ubuntu giữ bốn vai. Chi tiết ở [ctv-messages/2.design.md §3.4 và §9](../specs/ctv-messages/2.design.md#34-nơi-chạy-reader).

| Vai | Chạy bằng | Ghi chú |
|---|---|---|
| Zalo Reader | Dịch vụ hệ thống, tự bật lại | Giữ hồ sơ trình duyệt Zalo và tệp biến môi trường; chỉ tài khoản chạy dịch vụ đọc được ([ADR 0004](decisions/0004-reader-chay-tren-may-chu-ubuntu-khong-man-hinh.md)) |
| Màn hình quản lý | Container Docker, cổng 3003 chỉ nghe `127.0.0.1` | Triển khai từ GitLab CI/CD ([ADR 0005](decisions/0005-host-tren-may-chu-qua-cloudflare-tunnel-va-gitlab-runner.md)) |
| Cloudflare Tunnel | `cloudflared`, dịch vụ hệ thống | Trỏ `qldhv2.musongoku.id.vn` tới cổng 3003; không mở cổng vào từ Internet |
| GitLab Runner | Container, executor Docker, gắn `docker.sock` (tương đương root) | Protected, chỉ chạy job triển khai `app` từ `main`; không chạy kiểm thử hay Supabase local ([R-10](risks.md), [Q-SEC-4](quality/security.md)) |

Cơ sở dữ liệu và kho ảnh nằm ngoài máy chủ, trên Supabase.

## 9. Quyết định

Thư mục [decisions/](decisions/) chứa ADR:

- [0001](decisions/0001-doc-zalo-bang-playwright-tren-zalo-web.md): đọc tin nhóm Zalo bằng Playwright trên Zalo Web.
- [0002](decisions/0002-reader-tu-phuc-hoi-chi-bao-khi-can-dang-nhap-lai.md): Zalo Reader tự phục hồi, chỉ thông báo khi cần đăng nhập lại.
- [0003](decisions/0003-gui-ma-qr-len-man-hinh-quan-ly.md): gửi mã QR đăng nhập Zalo lên màn hình quản lý.
- [0004](decisions/0004-reader-chay-tren-may-chu-ubuntu-khong-man-hinh.md): Zalo Reader chạy trên máy chủ Ubuntu không có màn hình.
- [0005](decisions/0005-host-tren-may-chu-qua-cloudflare-tunnel-va-gitlab-runner.md): host ứng dụng trên máy chủ qua Cloudflare Tunnel, CI/CD bằng GitLab Runner.

## 10. Chất lượng

Thư mục [quality/](quality/), theo ISO/IEC 25010:2023:

- [security.md](quality/security.md)
- [reliability.md](quality/reliability.md)
- [performance.md](quality/performance.md)
- [maintainability.md](quality/maintainability.md)

## 11. Rủi ro và nợ kỹ thuật

Xem [risks.md](risks.md).
