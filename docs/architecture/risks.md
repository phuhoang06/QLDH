# Rủi ro và nợ kỹ thuật

Theo arc42 §11. Cập nhật khi tìm thấy rủi ro mới.

| ID | Rủi ro | Hậu quả | Giảm thiểu | Trạng thái |
|---|---|---|---|---|
| R-1 | Zalo không có cách chính thức để đọc tin nhóm; dùng trình duyệt tự động có thể trái điều khoản Zalo | `reader` ngừng đọc; tài khoản Zalo đăng nhập có thể bị khoá | [ADR 0001](decisions/0001-doc-zalo-bang-playwright-tren-zalo-web.md) chọn Playwright; chỉ đọc, không gửi; nên dùng tài khoản Zalo riêng cho `reader`; thông báo khi cần quét QR lại (Q-REL-3) | Chấp nhận, theo dõi |
| R-2 | Mã ứng dụng trên GitHub Pages là công khai | Ai cũng đọc được mã và khoá công khai | Dữ liệu chỉ được bảo vệ bằng quy tắc truy cập theo hàng, không dựa vào việc giấu mã (Q-SEC-1) | Đã giảm thiểu trong thiết kế |
| R-3 | Gói miễn phí của Supabase có thể tạm dừng dự án khi không hoạt động | Ứng dụng ngừng hiển thị dữ liệu | `reader` ghi đều nên dự án luôn hoạt động; xem lại khi chọn gói | Theo dõi |
| R-8 | Chưa có tiền lệ cho việc tải ảnh từ Zalo Web (ứng dụng tham khảo không làm) và chạy không hiện cửa sổ (nó chỉ chạy có cửa sổ) | Lưu ảnh (1.4) hoặc chạy không cửa sổ ([ADR 0003](decisions/0003-gui-ma-qr-len-man-hinh-quan-ly.md)) có thể không làm được như dự kiến | Thử cả hai trên Zalo Web thật trước T1 và T6; nếu chạy không cửa sổ không được thì dùng màn hình ảo (ADR 0004); nếu tải ảnh không được thì xem lại tiêu chí 1.4, 2.3 | Mở |
| R-9 | Đọc bù giới hạn 3 ngày (`BACKFILL_DAYS`) | Máy tắt hoặc chưa quét QR quá 3 ngày thì tin cũ hơn bị mất; vì chủ shop không vào Zalo nữa, tin đó không còn chỗ nào để xem lại | Chủ shop quyết có nâng giới hạn không; kiểm tra khi quét QR lại | Mở |
| R-7 | Ảnh làm kho lưu trữ đầy nhanh hơn tin chữ | Gói miễn phí hết dung lượng, ghi ảnh lỗi | Theo dõi dung lượng; xem lại giới hạn ảnh hoặc gói khi gần đầy | Theo dõi |
| R-4 | Máy chủ Ubuntu chạy `reader` hỏng, hết đĩa hoặc tắt | Tin bị lỡ trong lúc máy ngừng | Dịch vụ hệ thống tự bật lại; đọc bù khi chạy lại (1.5), giới hạn bởi R-9; theo dõi dung lượng đĩa ([ADR 0004](decisions/0004-reader-chay-tren-may-chu-ubuntu-khong-man-hinh.md)) | Theo dõi |
| R-5 | Giao diện Zalo Web đổi cấu trúc trang | `reader` không đọc được hoặc đọc sai, **mà chủ shop không được báo** (theo [ADR 0002](decisions/0002-reader-tu-phuc-hoi-chi-bao-khi-can-dang-nhap-lai.md) chỉ báo khi cần đăng nhập lại) | Gom mọi chỗ đọc trang vào một mô-đun; kiểm thử trên trang mẫu; giờ cập nhật gần nhất hiện trên màn hình (3.1); nhật ký của `reader` | Mở, chủ shop đã chấp nhận |
| R-6 | Zalo Web thường chỉ giữ một phiên web; chủ shop mở Zalo Web nơi khác thì `reader` mất phiên | Tin ngừng về tới khi quét QR lại | Báo `need_qr` trên `app` (3.3); khuyên dùng tài khoản riêng cho `reader` | Mở |
