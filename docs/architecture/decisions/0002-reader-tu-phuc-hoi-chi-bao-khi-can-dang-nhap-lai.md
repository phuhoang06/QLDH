# 0002. Zalo Reader tự phục hồi, chỉ thông báo khi cần đăng nhập lại

- Trạng thái: Đã chấp nhận
- Ngày: 2026-12-10
- Thay thế một phần [ADR 0001](0001-doc-zalo-bang-playwright-tren-zalo-web.md): phần hệ quả "phải có cảnh báo quá hạn cập nhật".

## Bối cảnh

Chủ shop muốn Zalo Reader đảm bảo nhận đủ tin từ các nhóm theo dõi, và không bị làm phiền bởi lỗi vặt. Chỉ có một việc người thật mới làm được: quét lại mã QR. Xem [ctv-messages](../../specs/ctv-messages/1.requirements.md).

## Các lựa chọn

1. **Tự phục hồi mọi lỗi, chỉ thông báo khi cần đăng nhập lại.**
2. Thông báo cả khi tin không cập nhật quá lâu (cảnh báo quá hạn).

## Quyết định

Chọn **1**.

- Lỗi mạng, trang treo, trình duyệt đóng: Zalo Reader tự thử lại, tự mở lại trình duyệt, rồi đọc bù tin bị lỡ.
- Chỉ khi Phiên Zalo hết hạn, hệ thống mới thông báo chủ shop cần quét QR lại.
- Sau khi đăng nhập lại, Zalo Reader đọc bù tin gửi trong lúc chưa đăng nhập, trong phạm vi Zalo Web còn hiện lịch sử.

## Hệ quả

- Cảnh báo quá hạn cập nhật (tiêu chí 3.2) bị bỏ. Nếu Zalo Web đổi giao diện ([R-5](../risks.md)) và Reader không đọc được vì lý do khác đăng nhập, chủ shop **không được báo**. Chỉ còn giờ "Lần cập nhật gần nhất" hiển thị trên màn hình (3.1) và log của Reader.
- "Đảm bảo nhận tin" có điều kiện: Phiên Zalo còn hợp lệ, Zalo Web còn hiện lịch sử, và máy chạy Reader đang bật ([R-4](../risks.md)).
- Thông báo chỉ hiện trên màn hình quản lý, không có kênh đẩy nào khác (xem [ADR 0003](0003-gui-ma-qr-len-man-hinh-quan-ly.md)).
