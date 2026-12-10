# 0003. Gửi mã QR đăng nhập Zalo lên màn hình quản lý

- Trạng thái: Đã chấp nhận
- Ngày: 2026-12-10
- Thay thế một phần [ADR 0001](0001-doc-zalo-bang-playwright-tren-zalo-web.md): phần "cửa sổ trình duyệt hiện hình" và "cần máy có trình duyệt".

## Bối cảnh

Chủ shop cần đăng nhập Zalo cho Zalo Reader bằng mã QR. Zalo Reader có thể chạy ở máy không ai ngồi trước, nên chủ shop không thể quét mã hiện trên máy đó. Xem [ctv-messages](../../specs/ctv-messages/1.requirements.md) (câu chuyện 5).

## Các lựa chọn

1. **Zalo Reader lấy mã QR từ Zalo Web và gửi lên màn hình quản lý**; chủ shop quét mã đó bằng điện thoại.
2. Hiện mã QR trong cửa sổ trình duyệt trên máy chạy Zalo Reader.

## Quyết định

Chọn **1**. Zalo Reader truy cập Zalo Web, chụp mã QR đăng nhập, ghi vào cơ sở dữ liệu. Màn hình quản lý hiện mã đó cho chủ shop. Khi Zalo Web đổi mã (mã hết hạn), Zalo Reader cập nhật mã mới. Khi đăng nhập xong, Zalo Reader xoá mã.

## Hệ quả

- Zalo Reader chạy được ở chế độ không cần màn hình, nên không cần máy có màn hình ([R-4](../risks.md) nhẹ đi).
- Mã QR là thông tin đăng nhập: chỉ tài khoản chủ shop đọc được, và bị xoá khi không còn cần (Q-SEC-3). Ai quét được mã QR bằng tài khoản Zalo của họ sẽ đăng nhập Zalo Reader vào tài khoản của họ, nên mã không được lộ.
- Màn hình quản lý trở thành nơi chủ shop đăng nhập Zalo, nên banner "cần quét QR" và mã QR nằm cùng một chỗ (3.3).
- Không có kênh đẩy ngoài màn hình quản lý: chủ shop chỉ thấy yêu cầu đăng nhập khi mở màn hình đó (chủ shop đã chốt là không cần kênh đẩy).
