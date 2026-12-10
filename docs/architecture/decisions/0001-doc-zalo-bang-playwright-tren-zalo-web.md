# 0001. Đọc tin nhóm Zalo bằng Playwright trên Zalo Web

- Trạng thái: Đã chấp nhận (hệ quả về cảnh báo quá hạn được thay bởi [ADR 0002](0002-reader-tu-phuc-hoi-chi-bao-khi-can-dang-nhap-lai.md); phần cửa sổ trình duyệt hiện hình và máy có trình duyệt được thay bởi [ADR 0003](0003-gui-ma-qr-len-man-hinh-quan-ly.md))
- Ngày: 2026-12-10

## Bối cảnh

Zalo không có cách chính thức để đọc tin nhóm ([R-1](../risks.md)). Cần một cách đọc cho nhiều nhóm do chủ shop chọn, không phải sửa gì trong Zalo. Xem [ctv-messages](../../specs/ctv-messages/1.requirements.md).

## Các lựa chọn

1. **Playwright điều khiển Zalo Web**, đăng nhập bằng mã QR, đọc tin hiện trên trang.
2. Thư viện không chính thức gọi thẳng giao thức của Zalo.
3. Nhờ ctv hoặc chủ shop chuyển tiếp tin sang nơi khác.

## Quyết định

Chọn **1**. Zalo Reader mở Zalo Web bằng Playwright. Khi chưa có phiên đăng nhập hợp lệ, trang đăng nhập với mã QR hiện ra để chủ shop quét bằng điện thoại. Chủ shop khai báo danh sách nhóm cần theo dõi bằng cấu hình.

## Lý do

- Dùng đúng đường đăng nhập mà Zalo cho người dùng (quét QR), không lưu mật khẩu.
- Chủ shop nhìn thấy trình duyệt đang làm gì, nên dễ kiểm tra.
- Không cần sửa nhóm hay nhờ ctv đổi thói quen.

## Hệ quả

- Giao diện Zalo Web đổi thì Reader có thể hỏng ([R-5](../risks.md)). Phải có cảnh báo quá hạn cập nhật (Q-REL-2).
- Zalo Web thường chỉ cho một phiên web cùng lúc: chủ shop đăng nhập Zalo Web ở nơi khác sẽ làm Reader mất phiên ([R-6](../risks.md)).
- Tệp lưu phiên đăng nhập là bí mật, không đưa vào repo (Q-SEC-2).
- Reader cần một máy chạy thường trực có trình duyệt ([R-4](../risks.md)).
- Việc dùng trình duyệt tự động có thể trái điều khoản của Zalo; rủi ro nằm ở tài khoản đăng nhập ([R-1](../risks.md)).
