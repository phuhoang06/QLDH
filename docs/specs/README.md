# Công cụ quản lý đơn hàng tập trung (QLDH)

Dành cho chủ shop. Trang này cho biết sản phẩm sinh ra để làm gì và các phần khớp với nhau thế nào.

## 1. Tầm nhìn

*Dành cho* **chủ shop nhận order hàng xuyên biên giới** *những người* **phải lục từng tin nhắn của cộng tác viên (ctv) trong nhóm Zalo để biết ai đang báo gì**, QLDH *là một* **công cụ quản lý tập trung** *giúp* **gom mọi tin nhắn của ctv về một nơi và xếp theo từng ctv**. *Không như* **việc cuộn nhóm Zalo và tự nhớ**, chủ shop mở một màn hình là thấy hết.

## 2. Mục tiêu

| # | Kết quả cho chủ shop | Cách đo |
|---|---|---|
| G1 | Xem toàn bộ tin nhắn của ctv ở một nơi, theo từng ctv, và không cần vào nhóm Zalo nữa | Mọi tin chữ và ảnh ctv gửi vào các nhóm đã chọn đều có trong danh sách chung; chủ shop không phải mở Zalo để xem nội dung |
| G2 | Tin mới hiện nhanh, chủ shop không phải chờ | Tin xuất hiện trong danh sách trong vòng 1 phút sau khi ctv gửi |
| G3 | Không phải canh công cụ: lỗi nào công cụ tự lo được thì tự lo, chủ shop chỉ phải làm khi cần đăng nhập Zalo lại | Chủ shop chỉ nhận thông báo khi cần quét lại mã QR, và tin gửi trong lúc chờ đăng nhập vẫn được lấy về sau đó |

## 3. Luồng sản phẩm

Sơ đồ trả lời: tin nhắn đi từ ctv đến chủ shop như thế nào. Hộp xanh đậm là phần QLDH đang làm, hộp viền xanh nền trắng là phần QLDH làm sau, hộp xám nét đứt do Zalo vận hành, hình người là người dùng.

```mermaid
usecase-beta
direction LR
actor ctv("Cộng tác viên"):::human
actor owner("Chủ shop"):::human
systemBoundary outsideBox["Do Zalo vận hành"]:::outsideGroup
  zalo["Các nhóm Zalo chủ shop chọn"]:::outside
end
systemBoundary hereBox["Công cụ QLDH"]:::hereGroup
  login["`Đăng nhập Zalo bằng mã QR
*ctv-messages*`"]:::key
  collect["`Gom tin nhắn từ nhóm
*ctv-messages*`"]:::key
  view["`Xem tin theo từng ctv
*ctv-messages*`"]:::key
  orders["Lên đơn và theo dõi đơn"]:::neighbour
end
ctv -- "nhắn vào nhóm" --> zalo
owner -- "quét mã QR" --> login
login --> collect
zalo --> collect
collect --> view
owner -- "mở xem" --> view
owner -- "sau này" --> orders

classDef human fill:#fff4d6,stroke:#c98a00
classDef key fill:#2f6fcf,stroke:#163d7a,stroke-width:3px,color:#ffffff
classDef neighbour fill:#ffffff,stroke:#2f6fcf,color:#0b2a5c
classDef outside fill:#f3f3f3,stroke:#888888,stroke-dasharray:5 5,color:#333333
classDef hereGroup fill:none,stroke:#2f6fcf
classDef outsideGroup fill:none,stroke:#999999,stroke-dasharray:5 5
```

Trong hình: ctv nhắn vào các nhóm Zalo như thường lệ. Khi cần đăng nhập Zalo, công cụ đưa mã QR lên màn hình quản lý để chủ shop quét bằng điện thoại, rồi vào Zalo thay chủ shop. Công cụ tự gom tin trong những nhóm đã chọn, chủ shop mở màn hình để xem theo từng ctv. Phần lên đơn và theo dõi đơn làm sau.

## 4. Bản đồ câu chuyện

Chủ shop đi qua ba việc: **kết nối Zalo** (làm một lần, và làm lại khi Zalo đăng xuất), **nhận tin** (ctv báo) và **xem tin** (chủ shop đọc). Việc **xử lý đơn** đến sau.

| Kết nối Zalo | Nhận tin | Xem tin | Xử lý đơn |
|---|---|---|---|
| [ctv-messages](ctv-messages/1.requirements.md): quét mã QR trên màn hình quản lý, chọn nhóm cần theo dõi | [ctv-messages](ctv-messages/1.requirements.md): tin trong nhóm tự vào danh sách chung, công cụ tự lo lỗi | [ctv-messages](ctv-messages/1.requirements.md): xem theo từng ctv, chỉ chủ shop xem được | Lên đơn, theo dõi đơn |

| Khả năng | Ai làm | Trạng thái |
|---|---|---|
| [ctv-messages](ctv-messages/1.requirements.md) | QLDH | Đang hoàn thiện yêu cầu, chưa làm |
| Lên đơn, theo dõi đơn | QLDH | Dự kiến, thiết kế sau |
| Trả lời ctv từ màn hình quản lý; xem nội dung tệp, thoại, video, hình dán | QLDH | Dự kiến, làm sau ([danh sách](ctv-messages/3.tasks.md#để-làm-sau)) |
| Các nhóm Zalo | Zalo | Dùng sẵn, không sửa |

## 5. Ngoài phạm vi

- Không trả lời ctv từ công cụ này ở giai đoạn này. Chủ shop không vào nhóm Zalo nữa, nên cách trả lời ctv chưa được thiết kế.
- Không lên đơn và không theo dõi đơn ở giai đoạn này.
- Không đọc nhóm Zalo nào ngoài danh sách nhóm chủ shop đã chọn.
- Không phân tích nội dung tin để tự tạo đơn.
- Không gửi thông báo qua thư điện tử hay tin nhắn: công cụ chỉ báo trên màn hình quản lý, khi chủ shop mở nó.
