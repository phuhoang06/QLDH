# Bảo mật

Cơ sở: OWASP ASVS mức 1; mô hình mối đe doạ STRIDE (chủ yếu Information disclosure và Spoofing).

| ID | Kịch bản | Đo | Kiểm tra | Ảnh hưởng |
|---|---|---|---|---|
| Q-SEC-1 | **Nguồn**: người lạ hoặc tài khoản khác chủ shop. **Kích thích**: gọi API đọc tin. **Môi trường**: ứng dụng chạy thật, mã ứng dụng công khai tại `qldhv2.musongoku.id.vn`. **Phản hồi**: hệ thống từ chối. | 0 hàng dữ liệu được trả về | Kiểm thử hợp đồng cho quy tắc truy cập theo hàng | [ctv-messages](../../specs/ctv-messages/1.requirements.md) 4.1, 4.2 |
| Q-SEC-2 | **Nguồn**: bất kỳ ai tải gói ứng dụng hoặc xem repo. **Kích thích**: tìm khoá bí mật. **Môi trường**: bản dựng đã triển khai lên `qldhv2.musongoku.id.vn`. **Phản hồi**: không có khoá dịch vụ, tệp lưu Phiên Zalo hay thông tin đăng nhập Zalo trong gói ứng dụng hay repo. | 0 khoá bí mật tìm thấy; tệp phiên nằm trong danh sách bỏ qua của git | Quét bí mật trong CI; xem lại thủ công gói ứng dụng khi đưa lên | [ctv-messages](../../specs/ctv-messages/1.requirements.md) (mọi tiêu chí) |
| Q-SEC-3 | **Nguồn**: người lạ hoặc tài khoản khác chủ shop. **Kích thích**: đọc Mã QR đăng nhập Zalo. **Môi trường**: Mã QR đang hiện trên màn hình quản lý. **Phản hồi**: hệ thống từ chối; Mã QR bị xoá ngay khi đăng nhập xong. Lý do: ai quét được Mã QR bằng tài khoản Zalo của họ sẽ đăng nhập Zalo Reader vào tài khoản của họ. | 0 hàng `zalo_login_request` trả cho tài khoản khác; không còn hàng nào khi `session_state = ok` | Kiểm thử hợp đồng cho quy tắc truy cập theo hàng; kiểm thử Given/When/Then xoá sau đăng nhập | [ctv-messages](../../specs/ctv-messages/1.requirements.md) 4.3, 5.1, 5.6, 5.7 |
