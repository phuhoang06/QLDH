# Hiệu năng

| ID | Kịch bản | Đo | Kiểm tra | Ảnh hưởng |
|---|---|---|---|---|
| Q-PER-1 | **Nguồn**: ctv. **Kích thích**: gửi một tin chữ vào nhóm. **Môi trường**: vận hành thường. **Phản hồi**: tin hiện trong danh sách chung. | 99% số tin hiện trong 60 giây | Metric `reader_message_delay_seconds` (histogram `received_at − sent_at`, [design §7](../../specs/ctv-messages/2.design.md#7-quan-sát)); kiểm thử tích hợp đo độ trễ một vòng đọc giả lập | [ctv-messages](../../specs/ctv-messages/1.requirements.md) 1.1 |
