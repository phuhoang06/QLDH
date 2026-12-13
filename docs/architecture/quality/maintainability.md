# Khả năng bảo trì (gồm quan sát)

Cơ sở: OpenTelemetry và W3C Trace Context.

| ID | Kịch bản | Đo | Kiểm tra | Ảnh hưởng |
|---|---|---|---|---|
| Q-MNT-2 | **Nguồn**: lập trình viên. **Kích thích**: gộp một thay đổi vào `main`. **Môi trường**: quy trình CI/CD trên GitLab CI/CD (kiểm thử trên Runner dùng chung của GitLab; chỉ job triển khai chạy trên Runner của máy chủ Ubuntu). **Phản hồi**: thay đổi chỉ được gộp khi kiểm thử tích hợp trên Supabase local đạt; migration và ứng dụng chỉ được triển khai tự động từ `main`, migration trước ứng dụng. Không sửa migration đã gộp. | 0 thay đổi vào `main` khi kiểm thử tích hợp đỏ; 0 migration đã gộp bị sửa | Chính quy trình CI/CD (hàm thích nghi): kiểm thử tích hợp bắt buộc, kiểm tra không sửa migration | [ctv-messages](../../specs/ctv-messages/1.requirements.md) (toàn bộ); [3.tasks.md](../../specs/ctv-messages/3.tasks.md#cicd) C1–C3 |
| Q-MNT-1 | **Nguồn**: người vận hành. **Kích thích**: tin không xuất hiện như mong đợi. **Môi trường**: vận hành thường. **Phản hồi**: dựa vào log và trace tìm ra vòng đọc nào lỗi và vì sao. | Mỗi vòng đọc có một span và một dòng log JSON mang `trace_id` | Kiểm thử đọc log của một vòng đọc giả lập | [ctv-messages](../../specs/ctv-messages/1.requirements.md) (toàn bộ) |
