# 0004. Zalo Reader chạy trên máy chủ Ubuntu không có màn hình

- Trạng thái: Đã chấp nhận
- Ngày: 2026-12-10

## Bối cảnh

Zalo Reader phải chạy thường trực và tự phục hồi ([ADR 0002](0002-reader-tu-phuc-hoi-chi-bao-khi-can-dang-nhap-lai.md)). Chủ shop chọn chạy trên một máy chủ Ubuntu không có giao diện desktop. Mã QR đã đi qua màn hình quản lý ([ADR 0003](0003-gui-ma-qr-len-man-hinh-quan-ly.md)), nên không ai cần nhìn màn hình của máy chủ.

## Các lựa chọn

1. **Chromium không cửa sổ (headless)** do Playwright điều khiển.
2. Chromium có cửa sổ, chạy trên màn hình ảo (Xvfb).
3. Chạy trên một máy có desktop.

## Quyết định

Chọn **1** làm mặc định. Nếu thử trên Zalo Web thật mà chế độ headless không đăng nhập hoặc không đọc được, chuyển sang **2**. Không chọn 3 vì chủ shop đã chọn máy chủ không có desktop.

## Hệ quả

- Máy chủ cần các thư viện hệ thống cho Chromium (Playwright có lệnh cài kèm thư viện cho Ubuntu).
- Zalo Reader chạy như một dịch vụ hệ thống tự bật lại khi tiến trình chết hoặc máy khởi động lại (tiêu chí 1.5, 1.10). Đây là lớp phục hồi ngoài, bên cạnh việc tự mở lại trình duyệt trong chương trình.
- Thư mục hồ sơ trình duyệt (chứa phiên Zalo) nằm trên đĩa của máy chủ, chỉ tài khoản chạy dịch vụ được đọc, không đưa vào repo (Q-SEC-2). Khoá và cấu hình nằm trong tệp biến môi trường cùng quyền hạn chế.
- [R-4](../risks.md) giảm: máy chủ luôn bật. Còn phải theo dõi việc máy chủ hỏng hoặc hết đĩa.
- Chưa biết headless có chạy được với Zalo Web không (ứng dụng tham khảo chỉ chạy có cửa sổ, [R-8](../risks.md)). Phải thử trên chính máy chủ Ubuntu này trước khi viết phần còn lại.
