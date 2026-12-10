# Nguyên tắc Kiến trúc, Thiết kế & Mã nguồn

## Nguyên tắc 1: Đơn giản hóa thông qua Chuẩn hóa & Bám sát Tầng dưới

> **Tôn chỉ cốt lõi:** Với mọi bài toán, hãy bám sát trực tiếp các giao thức tầng dưới đã được chuẩn hóa, phổ biến và các đặc tả công nghiệp thay vì tạo ra các lớp trừu tượng tự chế.

### 1. REST API & Ngữ nghĩa HTTP
- **Tuân thủ nghiêm ngặt giao thức (RFC 9110):** Sử dụng các phương thức HTTP (`GET`, `POST`, `PUT`, `PATCH`, `DELETE`) đúng theo ngữ nghĩa tiêu chuẩn.
- **Mã trạng thái chính xác:** Trả về mã trạng thái HTTP tiêu chuẩn; tuyệt đối không trả về `200 OK` kèm payload thông báo lỗi.
- **Header tiêu chuẩn:** Tận dụng các header tiêu chuẩn cho kiểm soát bộ nhớ đệm (cache control), phân quyền (authorization), thương lượng nội dung (content negotiation) và tính lũy đẳng (`Idempotency-Key`).
- **Payload lỗi tiêu chuẩn (RFC 9457):** Định dạng tất cả phản hồi lỗi API theo chuẩn Problem Details.

### 2. Tiêu chuẩn Kiến trúc & Bảo mật
- **Bảo mật theo chuẩn công nghiệp:** Tuân thủ nghiêm ngặt OAuth 2.0, OIDC, PKCE và JWT/JWKS; không bao giờ tự triển khai cơ chế xác thực hoặc mã hóa tùy chỉnh.
- **Tiêu chuẩn Contract & Sự kiện:** Chuẩn hóa schema theo OpenAPI 3.x và truyền tin sự kiện (event messaging) theo CloudEvents.
- **Cấu hình dưới dạng Dữ liệu (12-Factor):** Lấy toàn bộ cấu hình và thông tin xác thực từ biến môi trường hoặc dịch vụ cấu hình; không bao giờ hardcode thông tin xác thực hoặc secret.
- **Mẫu thiết kế khả năng chịu lỗi (Resilience Patterns):** Sử dụng các mẫu chịu lỗi liên dịch vụ định danh chuẩn (timeouts, backoff retries, circuit breakers) thay vì các vòng lặp retry tự viết.

### 3. Gắn kết Nghiệp vụ & Vận hành
- **Ranh giới Miền nghiệp vụ (Domain Boundaries):** Căn chỉnh ranh giới service và module theo các bounded context trong DDD và quyền sở hữu vận hành.
- **Kiến trúc dễ lần vết (Walkable Architecture):** Giữ cho luồng xử lý yêu cầu đầu-cuối minh bạch, không có các tầng điều hướng gián tiếp khó hiểu hay quá nhiều lớp proxy dư thừa.
- **Điểm tích hợp có thể truy vết:** Mọi tính năng được nêu trong tài liệu đều phải ánh xạ tới một thành phần cụ thể và một luồng thực thi kiểm chứng được.
- **Đồng bộ hóa kiểm thử:** Các bài kiểm thử contract và tích hợp phải chạy trên đúng những giao diện tiêu chuẩn (REST, OIDC, OTLP) được dùng trong môi trường production.

### 4. Tiêu chuẩn Dữ liệu & Schema
- **Di trú Schema (Schema Migrations):** Quản lý thay đổi cơ sở dữ liệu thông qua các bản migration tiến một chiều (forward-only) có kiểm soát phiên bản, không chạy DDL tùy tiện.
- **Tương đồng Dev–Prod:** Đảm bảo hành vi cơ sở dữ liệu ở môi trường phát triển cục bộ không sai lệch về mặt ngữ nghĩa so với production theo cách có thể che giấu lỗi.
- **Đánh phiên bản tường minh:** Ưu tiên mở rộng bổ sung (additive-first) khi nâng phiên bản API, kèm thời hạn ngừng hỗ trợ (deprecation window) được ghi rõ cho các thay đổi phá vỡ tương thích.

---

## Nguyên tắc 2: Phạm vi Thay đổi — Tối thiểu, Có ranh giới và Hoàn chỉnh theo Chiều dọc

> **Tôn chỉ cốt lõi:** Mọi thay đổi nên nhỏ nhất có thể, nhưng không bao giờ nhỏ hơn một lát cắt dọc hoàn chỉnh (complete vertical slice) xuyên suốt một bounded context duy nhất.

### 1. Giới hạn dưới — Tính hoàn chỉnh theo Chiều dọc
- **Lát cắt đầu-cuối (End-to-End Slices):** Mọi thay đổi phải đi qua đầy đủ các tầng cần thiết để vận hành trọn vẹn trong bounded context của nó (entrypoint → business logic → data access → DB); không bao giờ để tầng bị stub hoặc chưa kết nối.
- **Tách theo đường ghép (Seam Splitting):** Nếu một lát cắt đầy đủ quá lớn, chỉ tách dọc theo các đường ghép nội bộ (ví dụ: entrypoint ↔ business logic) được định nghĩa bởi các interface tường minh đã kiểm thử contract.
- **Đồng bộ kiểm thử:** Kiểm thử tự động các contract tại đường ghép giống hệt với hành vi trên production.

### 2. Giới hạn trên — Đóng gói theo Ngữ cảnh (Context Containment)
- **Cô lập ranh giới nghiêm ngặt:** Không bao giờ truy cập trực tiếp vào logic nghiệp vụ, mã truy xuất dữ liệu hoặc bảng cơ sở dữ liệu thuộc về một bounded context khác.
- **Tích hợp dựa trên Contract:** Mọi tương tác liên ngữ cảnh (cross-context) chỉ được phép thực hiện thông qua các contract đã công bố (OpenAPI REST endpoint hoặc CloudEvents).
- **Thay đổi theo từng Context:** Các tính năng liên quan nhiều context phải được tách thành những thay đổi độc lập cho từng context, mỗi phần đều đảm bảo hoàn chỉnh theo chiều dọc.

### 3. Kỷ luật về Quy mô & Kiểm chứng
- **Diff tối thiểu khả thi:** Tránh gộp chung các tính năng không liên quan, các lớp trừu tượng phỏng đoán tương lai hoặc các cải tiến ngoài phạm vi.
- **Tín hiệu cảnh báo ranh giới:** Xem việc phải sửa vào phần nội bộ của một context khác là dấu hiệu cần tạo contract công bố thay vì mở rộng phạm vi thay đổi.
- **Tự kiểm tra trước khi Merge:** Xác nhận: (1) Có hoạt động đầu-cuối (end-to-end) không? (2) Có chỉ sửa đúng một bounded context không? (3) Các tương tác liên context có đi qua contract đã công bố không?

---

## Nguyên tắc 3: Kỷ luật Kỹ thuật Xuyên suốt — Khả năng Quan sát, Chất lượng & Mô-đun hóa Chống Nguyên khối

> **Tôn chỉ cốt lõi:** Các mối quan tâm xuyên suốt (cross-cutting concerns) là yêu cầu kiến trúc nền tảng. Mọi thành phần đều phải có khả năng quan sát mặc định, được xác minh qua kiểm thử tự động và được phân tách thành các đơn vị đơn trách nhiệm.

### 1. Khả năng Quan sát mặc định (Tracing, Logging & Metrics)
- **Truy vết phân tán (Distributed Tracing):** Lan truyền chuẩn W3C Trace Context (`traceparent`) qua mọi điểm vào bên ngoài (HTTP, messaging, RPC/MCP) và ghi nhận trạng thái cùng ngoại lệ lên các span đang hoạt động.
- **Log có cấu trúc và liên kết ngữ cảnh:** Xuất log dạng máy đọc được (JSON/key-value) có chèn `trace_id` và `span_id` đang hoạt động; tách biệt log khỏi luồng `stdout` của giao thức.
- **Chỉ số đo lường (Telemetry Metrics):** Chuẩn hóa các chỉ số vận hành cốt lõi (số lần gọi, phân bố độ trễ/histogram, tỷ lệ lỗi) và xuất bất đồng bộ qua các giao thức tiêu chuẩn (OTLP/Prometheus).

### 2. Xác minh Hướng kiểm thử mặc định (Test-Driven Verification)
- **BDD:** Thực hành phát triển hướng hành vi (Behavior-Driven Development); mỗi bài kiểm thử đặt tên rõ tình huống cụ thể (Given/When/Then) và rủi ro mà nó bảo vệ.
- **Ngưỡng xác minh tự động tối thiểu:** Bắt buộc có kiểm thử tự động cho mọi tính năng, bản sửa lỗi và tái cấu trúc trước khi merge; không bao giờ bỏ qua bước xác minh.
- **Kiểm thử Đường ghép & Contract:** Kiểm thử dựa trên các đường ghép interface tường minh; chỉ mock tại các interface ranh giới bên ngoài và xác minh logic nghiệp vụ một cách tất định.
- **Kịch bản toàn diện:** Tổ chức kiểm thử theo kịch bản chính trước (luồng thành công / happy path của từng hành vi), sau đó đến các trường hợp biên, điều kiện lỗi, khả năng chịu lỗi (timeout, retry) và việc lan truyền telemetry.

### 3. Kiến trúc Chống God Module & God File
- **Đơn trách nhiệm (Single Responsibility):** Phân tách các module và tệp nguyên khối thành các module chuyên biệt đơn mục đích (`config`, `auth`, `client`, `domain`, `server`, `telemetry`, `cli`).
- **Phụ thuộc một chiều:** Đảm bảo luồng phụ thuộc chỉ đi theo một hướng nghiêm ngặt (tầng điều phối phụ thuộc vào abstraction; tầng hạ tầng cài đặt interface), không có tham chiếu vòng.
- **Bảo toàn Contract qua Facade:** Sử dụng mẫu Facade khi tái cấu trúc mã nguồn cũ để duy trì tương thích ngược trong khi ủy thác xử lý cho các hệ thống con đã được mô-đun hóa.
