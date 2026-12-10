# Độ tin cậy

Cơ sở: SLI và SLO theo Google SRE. Quyết định nền: [ADR 0002](../decisions/0002-reader-tu-phuc-hoi-chi-bao-khi-can-dang-nhap-lai.md).

| ID | Kịch bản | Đo | Kiểm tra | Ảnh hưởng |
|---|---|---|---|---|
| Q-REL-1 | **Nguồn**: sự cố mạng hoặc khởi động lại `reader`. **Kích thích**: `reader` dừng rồi chạy lại, hoặc Zalo lỗi tạm thời. **Môi trường**: vận hành thường. **Phản hồi**: đọc bù tin bị lỡ, không ghi trùng. | 0 tin mất và 0 tin trùng, khi Phiên Zalo hợp lệ và Zalo Web còn hiện lịch sử | Kiểm thử Given/When/Then "dừng rồi bật lại" | [ctv-messages](../../specs/ctv-messages/1.requirements.md) 1.2, 1.5, 1.11 |
| Q-REL-2 | **Nguồn**: lỗi không phải đăng nhập (mất mạng, trang treo, trình duyệt đóng). **Kích thích**: lỗi xảy ra khi `reader` đang chạy. **Môi trường**: vận hành thường. **Phản hồi**: `reader` tự phục hồi, không thông báo chủ shop. | Đọc lại được trong 2 phút kể từ khi lỗi hết; đọc bù mỗi nhóm xong trong 5 phút (`BACKFILL_MAX_STEPS` × `BACKFILL_SETTLE_SECONDS`); 0 thông báo gửi cho chủ shop | Kiểm thử Given/When/Then rút mạng, treo trang, đóng trình duyệt | [ctv-messages](../../specs/ctv-messages/1.requirements.md) 1.10, 3.4 |
| Q-REL-3 | **Nguồn**: Zalo đăng xuất `reader`. **Kích thích**: Phiên Zalo hết hạn. **Môi trường**: vận hành thường. **Phản hồi**: thông báo đúng một lần cho chủ shop và hiện Mã QR. | Thông báo phát ra trong 1 phút kể từ khi phát hiện | Kiểm thử Given/When/Then về `session_state` | [ctv-messages](../../specs/ctv-messages/1.requirements.md) 3.3, 5.1 |

**SLO đề xuất**: 99% số tin hiện trong danh sách trong 60 giây khi Phiên Zalo hợp lệ, tính theo tháng. Chưa đo được cho đến khi có T5 (xem [3.tasks.md](../../specs/ctv-messages/3.tasks.md)).

**Giới hạn đã chấp nhận**: vì chỉ thông báo khi cần đăng nhập lại, lỗi khác mà `reader` không tự phục hồi được (ví dụ Zalo Web đổi giao diện, [R-5](../risks.md)) sẽ không được báo. Chỉ có giờ cập nhật gần nhất (3.1) và nhật ký (Q-MNT-1) để phát hiện.
