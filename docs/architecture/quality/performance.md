# Hiệu năng

| ID | Kịch bản | Đo | Kiểm tra | Ảnh hưởng |
|---|---|---|---|---|
| Q-PER-1 | **Nguồn**: ctv. **Kích thích**: gửi một tin chữ vào nhóm. **Môi trường**: vận hành thường. **Phản hồi**: tin hiện trong danh sách chung. | 99% số tin hiện trong 60 giây | Log của `reader` ghi `sent_at` và `received_at`; so sánh hằng ngày | [ctv-messages](../../specs/ctv-messages/1.requirements.md) 1.1 |
