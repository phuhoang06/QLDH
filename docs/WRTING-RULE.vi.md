# Quy tắc Viết Đặc tả (Spec Writing Rules)

Cách chúng ta viết, tổ chức và thay đổi các tài liệu đặc tả (spec). Tài liệu này dành cho bất kỳ ai viết hoặc rà soát spec, dù là con người hay agent; `specsmd` agent sẽ nạp các quy tắc này ở mọi giai đoạn. Mọi tài liệu đều được viết bằng ngôn ngữ rõ ràng, dễ hiểu (§9).

## 1. Mục đích

Một bản spec trả lời ba câu hỏi cho bất kỳ ai tham gia dự án sau này:

1. **Ý định (Intent)**: năng lực (capability) này tồn tại để làm gì và phục vụ cho ai.
2. **Ngữ cảnh (Context)**: các ràng buộc, nguồn thông tin và quyết định làm nền tảng để xây dựng nó.
3. **Kế hoạch (Plan)**: cách nó được thiết kế và bàn giao.

Spec là **tài liệu sống** (living documentation / docs-as-code): chúng mô tả hệ thống đúng như cách nó đang vận hành hiện tại và được cập nhật trong cùng một PR với mã nguồn. Lịch sử thay đổi nằm trong các bản ghi quyết định kiến trúc (ADR) và git.

Chúng ta quản lý hai loại yêu cầu theo cách khác nhau:

- **Chức năng (Functional)**: những gì người dùng cuối có thể nhìn thấy và thực hiện. Loại này thuộc về một capability cụ thể.
- **Chất lượng (Quality)**: bảo mật, độ tin cậy, hiệu năng, khả năng quan sát, v.v. Loại này xuyên suốt nhiều capability và thường chỉ bộc lộ rõ khi sản phẩm phát triển lớn hơn.

## 2. Cấu trúc: Bức tranh tổng thể và phân rã

```
docs/
  specs/                   góc nhìn sản phẩm: mỗi capability một thư mục, không chứa gì khác
    README.md              bức tranh tổng thể: tầm nhìn, mục tiêu, luồng sản phẩm, story map
    <capability>/          một bounded context
      1.requirements.md    ý định, ngữ cảnh, bảng thuật ngữ, user story, tiêu chí
      2.design.md          cấu trúc, contract, giá trị tinh chỉnh (tuning values), kiểm thử
      3.tasks.md           kế hoạch bàn giao theo các lát cắt dọc
  architecture/            góc nhìn kiến trúc, theo thứ tự arc42 (ISO/IEC/IEEE 42010)
    README.md              arc42 §1–12: ràng buộc, ngữ cảnh, khối xây dựng → 2.design.md
    quality/               §10 yêu cầu xuyên suốt, phân loại theo ISO/IEC 25010
    risks.md               §11 rủi ro và nợ kỹ thuật
    decisions/             §9 các ADR
  WRITING-RULES.md         cách viết và thay đổi cả hai góc nhìn (chính là file này)
```

- **Hai góc nhìn**: `docs/specs/` là góc nhìn sản phẩm, dành cho người trực tiếp xây dựng một capability. `docs/architecture/` là góc nhìn kiến trúc, dành cho người nhìn xuyên suốt giữa các capability. Phần mô tả yêu cầu và mô tả kiến trúc được tách riêng (theo ISO/IEC/IEEE 29148 và 42010); bên trong `docs/specs/` chỉ chứa các thư mục capability.
- **Bản đồ tổng thể (Map)** (`docs/specs/README.md`): bức tranh toàn cảnh một trang về sản phẩm, viết theo quy định tại §2.1. Trọng tâm của nó là một user story map (theo Jeff Patton).
- **Capability**: một bounded context trong thiết kế hướng miền (DDD) với một ngôn ngữ chung thống nhất (Ubiquitous Language — thể hiện trong Glossary của nó), tương ứng với một ranh giới module trong mã nguồn.
- **Tách (Split)** một capability khi nó phục vụ nhiều hơn một hoạt động (activity) trên bản đồ hoặc cần hai bảng thuật ngữ (glossary) khác nhau. Tách dọc theo các đường ghép thiết kế (design seams); các yêu cầu được chuyển đi sẽ được đánh số lại trong capability mới theo §6.
- **Yêu cầu (Requirement)**: một user story kèm các tiêu chí chấp nhận (acceptance criteria). Story phải đạt chuẩn INVEST: độc lập (independent), có thể thương lượng (negotiable), mang lại giá trị (valuable), ước lượng được (estimable), nhỏ gọn (small) và kiểm thử được (testable). Hãy tách nhỏ nếu story quá lớn không thể bàn giao trong một lát cắt dọc.

### 2.1 Bức tranh tổng thể (`docs/specs/README.md`)

Người mới tham gia đọc tài liệu này để hiểu vì sao sản phẩm tồn tại và các phần của nó khớp với nhau ra sao. Nó mô tả **toàn bộ sản phẩm**, không chỉ riêng repo này.

**Các mục, theo đúng thứ tự sau:**

| # | Mục | Trả lời cho | Hình thức |
|---|---|---|---|
| 1 | Tầm nhìn (Vision) | Sản phẩm dành cho ai, giải quyết vấn đề gì và tại sao chọn cách tiếp cận này | Một câu theo mẫu của Moore: *Dành cho (For)* … *những người (who)* … *[sản phẩm] (the)* … *là một (is a)* … *giúp (that)* … *Khác với (Unlike)* … |
| 2 | Mục tiêu (Goals) | Thành công trông như thế nào đối với người dùng | 3–5 kết quả đầu ra, mỗi kết quả kèm thước đo nếu có |
| 3 | Luồng sản phẩm (Product flow) | Ai và cái gì tham gia, và công việc di chuyển từ đầu đến cuối như thế nào | Biểu đồ hoặc văn bản ngắn, theo quy tắc biểu đồ bên dưới |
| 4 | Story map | Capability nào phục vụ hoạt động nào | Các hoạt động xếp hàng ngang, các capability xếp bên dưới, sau đó là bảng trạng thái |
| 5 | Ngoài mục tiêu (Non-goals) | Những gì sản phẩm chủ đích không làm | Một danh sách |

- **Chỉ dùng ngôn ngữ của người dùng**: viết sao cho chủ sản phẩm (owner) hiểu và quan tâm (§9). Framework, giao thức, backend và các ADR về công nghệ thuộc về góc nhìn kiến trúc.
- **Toàn bộ sản phẩm, kèm đánh dấu chủ sở hữu**: luồng sản phẩm và story map bao phủ mọi bước người dùng đi qua, kể cả những bước do hệ thống khác xử lý. Trạng thái của mỗi capability cần ghi rõ bên nào bàn giao:
  - *built here* (xây dựng tại đây), kèm trạng thái xây dựng;
  - *owned by <system>* (thuộc quyền sở hữu của <hệ thống>), dẫn link tới spec của hệ thống đó nếu có;
  - *planned* (đã lên kế hoạch).
- **Quy tắc biểu đồ**: văn bản thuần là đủ nếu chỉ có một tác nhân (actor) và một kênh (channel). Hãy vẽ biểu đồ luồng sản phẩm khi có nhiều hơn một tác nhân hoặc kênh, hoặc có bất kỳ tác nhân tự động nào (như trợ lý AI, hệ thống tích hợp). Vẽ theo quy tắc ở §8, đồng thời:
  - Dùng `usecase-beta` cho luồng sản phẩm, và `stateDiagram-v2` cho vòng đời mà người dùng có thể nhìn thấy (ví dụ: các trạng thái của một đơn hàng).
  - Trong luồng sản phẩm, ghi tên capability trong mọi ô do repo này xây dựng; story map sẽ liên kết chúng lại.
  - Thể hiện những gì người dùng trải nghiệm. Các container và giao thức thuộc về biểu đồ C4 ở góc nhìn kiến trúc (§5).

## 3. Viết yêu cầu chức năng (Functional Requirements)

- **Giới thiệu (Introduction)**: nêu vấn đề, người dùng, nguồn chân lý (source of truth), các ràng buộc và **ngoài mục tiêu (non-goals)**.
- **Tiêu chí (Criteria)**: viết theo cú pháp EARS (Easy Approach to Requirements Syntax: WHEN / WHILE / IF … THE … SHALL). Mỗi tiêu chí phải đáp ứng các thuộc tính chất lượng của ISO/IEC/IEEE 29148: cần thiết (necessary), không mơ hồ (unambiguous), đơn lẻ/một ý (singular), khả thi (feasible), kiểm chứng được (verifiable).
- **Mã định danh (IDs)**: mỗi yêu cầu và tiêu chí được cấp một ID ổn định trong phạm vi capability của nó (`orders 1.2`). Không bao giờ đánh số lại, và không bao giờ tái sử dụng một ID đã loại bỏ. Các bài kiểm thử ghi rõ tên các ID mà chúng xác minh (BDD Given/When/Then).
- **Bài kiểm tra tinh chỉnh (The tweak test)** (cái gì đặt ở đâu): chỉ giữ lại một giá trị cụ thể trong `1.requirements.md` nếu người dùng hoặc chủ sản phẩm sẽ nhận ra hoặc phản đối nếu giá trị đó thay đổi một chút. Nếu một tiêu chuẩn đã định nghĩa sẵn giá trị đó, hãy nêu tên tiêu chuẩn. Mọi thứ còn lại đưa vào `2.design.md` (Tuning Values, Contracts): ngưỡng (thresholds), thời gian chờ (timings), số lần thử lại (retries), tên API và sự kiện, mã lỗi, định dạng markup, định dạng lưu trữ. Thay thế giá trị cụ thể bằng một thuật ngữ trong Glossary giải thích mục đích của nó, để tiêu chí vẫn giữ được tính kiểm thử.

## 4. Yêu cầu chất lượng (Quality Requirements)

Các yêu cầu chất lượng thường có **ý nghĩa kiến trúc (architecturally significant)**: chúng định hình cấu trúc hệ thống và tốn kém nhất nếu phát hiện muộn. Yêu cầu và kiến trúc cùng phát triển song hành (mô hình Twin Peaks), vì vậy hãy dự kiến sẽ còn phát hiện thêm nhiều yêu cầu mới.

- **Danh mục (Catalogue)**: `docs/architecture/quality/` có một file cho mỗi đặc tính của ISO/IEC 25010:2023 có áp dụng, chẳng hạn `security.md`, `reliability.md`, `performance.md` và `interaction.md`. Khả năng quan sát (Observability) nằm trong `maintainability.md`.
- **Hình thức (Form)**: viết mỗi yêu cầu dưới dạng một kịch bản thuộc tính chất lượng (quality attribute scenario theo SEI): nguồn kích thích (source), kích thích (stimulus), môi trường (environment), phản hồi (response), **thước đo phản hồi (response measure)**. Cấp cho nó một ID (`Q-SEC-3`).
- **Mức chuẩn cơ sở (Baselines)**: dẫn chiếu tiêu chuẩn thay vì viết lại:
  - Bảo mật (Security): OWASP ASVS (nêu rõ cấp độ) và mô hình mối đe dọa STRIDE.
  - Độ tin cậy và hiệu năng (Reliability and performance): các chỉ số và mục tiêu mức dịch vụ (SLI và SLO) kèm ngân sách lỗi — error budget (Google SRE).
  - Khả năng quan sát (Observability): OpenTelemetry và W3C Trace Context.
  - Khả năng tiếp cận (Accessibility): WCAG 2.2 AA.
  - Quyền riêng tư (Privacy): luật bảo vệ dữ liệu hiện hành áp dụng cho hệ thống.
- **Liên kết (Link)**: file `1.requirements.md` của mỗi capability liệt kê các ID chất lượng ràng buộc lên nó. Ngược lại, mỗi yêu cầu chất lượng liệt kê các capability bị ảnh hưởng.
- **Xác minh (Verify)**: bảo chứng mọi yêu cầu chất lượng bằng một bước kiểm tra tự động nếu có thể (một fitness function: bài kiểm thử, ngân sách giới hạn, lint hoặc cảnh báo). Nếu không thể tự động hóa, hãy nêu tên quy trình rà soát dùng để kiểm tra nó.

### Tìm các yêu cầu ẩn

- **Khi bắt đầu một capability**: rà soát qua các đặc tính của ISO 25010. Với mỗi đặc tính, hãy liên kết với một yêu cầu sẵn có, thêm yêu cầu mới, hoặc ghi "không áp dụng" (not applicable) kèm lý do.
- **Khi ngữ cảnh thay đổi**: rà soát lại danh sách. Các tác nhân kích hoạt bao gồm: một cột mốc mới (milestone), một sự cố hoặc báo cáo hậu kiểm (postmortem), một tích hợp hoặc loại dữ liệu mới, lượng người dùng hoặc dữ liệu tăng lên, và quy định pháp lý mới.
- **Khi phát hiện khoảng trống (gap)**: bổ sung vào `docs/architecture/quality/`, ghi nhận thành rủi ro hoặc nợ kỹ thuật trong `docs/architecture/risks.md` (arc42 §11) cho đến khi đáp ứng được, và tạo một ADR nếu nó làm thay đổi cấu trúc.

## 5. Thiết kế, quyết định và kế hoạch

- **`2.design.md`**: chỉ sử dụng những cấp độ C4 bạn cần (context, container, component). Bổ sung contracts (OpenAPI, CloudEvents, lỗi chuẩn RFC 9457), mô hình dữ liệu (data models), Tuning Values (tên, giá trị, tiêu chí, lý do, hằng số trong code), xử lý lỗi và chiến lược kiểm thử. Dùng arc42 như một danh sách kiểm tra (checklist), không phải một biểu mẫu cứng nhắc.
- **Quyết định (Decisions)**: viết một ADR (định dạng MADR) trong `docs/architecture/decisions/` cho mỗi sự đánh đổi (trade-off), tái cấu trúc hoặc lựa chọn có ý nghĩa kiến trúc. ADR là bất biến (immutable): hãy tạo ADR mới thay thế (supersede) thay vì sửa ADR cũ. Chỗ duy nhất được phép sửa là dòng Status, để ghi rõ ADR nào thay thế nó (theo MADR).
- **`3.tasks.md`**: các lát cắt dọc trong một bounded context duy nhất (AGENTS.md Nguyên tắc 2). Mỗi task nêu rõ các ID yêu cầu mà nó bàn giao.

## 6. Thay đổi hệ thống

- **Delta trước (Delta first)**: viết thay đổi dưới dạng các yêu cầu ADDED / MODIFIED / REMOVED / RENAMED đối chiếu với các spec bị ảnh hưởng (theo phong cách OpenSpec). Gộp (merge) phần delta này vào spec trong cùng một PR với mã nguồn, để nhánh `main` luôn mô tả đúng hệ thống đang chạy.
- **Phân tích tác động (Impact analysis)**: trước khi thay đổi, truy vết các ID bị ảnh hưởng xuyên suốt từ thiết kế, mã nguồn đến kiểm thử.
- **Tái cấu trúc (Restructuring)**: khi một thay đổi vượt qua ranh giới giữa các capability hoặc làm dịch chuyển ranh giới, hãy viết ADR trước, sau đó viết một delta cho mỗi capability. Cập nhật bản đồ tổng thể (map). Một yêu cầu di chuyển trong nội bộ cùng một capability thì giữ nguyên ID. Một yêu cầu chuyển sang capability khác sẽ lấy số thứ tự trống kế tiếp ở đó, vì ID được gắn phạm vi theo từng capability. Dù theo cách nào, phải ghi chú nguồn gốc cũ ("trước đây là walk-in 1.1"), và ID cũ bị cho nghỉ hưu (retired), không dùng lại.
- **Loại bỏ (Retiring)**: một yêu cầu REMOVED phải nêu lý do trong PR hoặc ADR, và các bài kiểm thử của nó được xóa bỏ cùng lúc.

## 7. Tự kiểm tra trước khi phê duyệt

- [ ] Ý định, ngữ cảnh và các mục ngoài phạm vi (non-goals) đều rõ ràng; bản đồ tổng thể có liên kết tới capability.
- [ ] Mọi tiêu chí đều viết theo EARS, đạt chuẩn 29148 và bài kiểm tra tinh chỉnh (tweak test), và có ID ổn định.
- [ ] Đã rà soát đủ ISO 25010, và các ID chất lượng được liên kết hai chiều.
- [ ] Mọi thay đổi cấu trúc hoặc đánh đổi đều có ADR.
- [ ] Phần delta đã được gộp vào spec, và mọi ID thay đổi đều truy vết được tới các bài kiểm thử.
- [ ] Một người rà soát không phải tác giả vẫn có thể tìm thấy, hiểu và hành động dựa trên tài liệu mà không cần hỏi lại tác giả (§9).

## 8. Biểu đồ (Diagrams)

Biểu đồ được viết bằng Mermaid trực tiếp trong markdown, nhờ đó chúng có thể được diff và review trong PR như mã nguồn. Không dùng file ảnh. Các chú giải (legend) bên dưới là nơi duy nhất định nghĩa kiểu dáng hiển thị.

- **Mỗi biểu đồ một câu hỏi**: câu văn ngay trước biểu đồ nêu rõ nó trả lời cho câu hỏi gì. Dùng `usecase-beta` khi có con người trong biểu đồ (§8.1), `flowchart` khi không có con người, và `stateDiagram-v2` cho vòng đời trạng thái. Mọi loại biểu đồ khác cần cập nhật mục này trước khi sử dụng.
- **Màu sắc theo vai trò**: gán cho mỗi ô (box) và mỗi nhóm (subgraph) một class từ các chú giải bên dưới, và sao chép chính xác các dòng `classDef` đó. Không dùng màu nào khác và không dùng dòng `style`. Mỗi màu nền đều có màu chữ tối/tương phản riêng để biểu đồ đọc được ở cả chế độ sáng và tối.
- **Chú giải ngay trong mô tả**: câu văn ngay trước biểu đồ cũng nêu tên các màu được dùng bằng lời (ví dụ: "các ô nét đứt màu xám chạy bên ngoài repo này").
- **Con người trông giống con người**: vẽ mọi tác nhân là con người (khách hàng, đầu bếp, nhân viên, chủ quán, người vận hành) bằng `actor`, thứ mà Mermaid hiển thị thành hình người que. Không bao giờ vẽ người thành một ô chữ nhật. Chỉ con người mới có hình người: Trợ lý (Assistant), Zalo và các hệ thống khác đều là ô chữ nhật, ngay cả khi chúng tự động hành động. Dùng thống nhất một tên cho mỗi vai trò trong mọi biểu đồ, và mỗi vai trò chỉ vẽ một lần.
- **Hình khối**: trong flowchart, cơ sở dữ liệu là hình trụ `[(…)]`, và sự kiện trình duyệt qua `window` là hình tròn `((…))`. Mọi thứ khác là ô chữ nhật thường `[…]`.
- **Nhóm (Groups)**: dùng `subgraph` (hoặc `systemBoundary` trong biểu đồ use case) cho các ô đi cùng nhau, như các bước xây dựng trong repo này, các hệ thống bên ngoài, hoặc một module dùng chung. Gán class `hereGroup` khi chứa các ô xây dựng tại đây và `outsideGroup` khi chứa các ô bên ngoài.
- **Nhãn (Labels)**: mô tả ô đó là gì trong vài từ, sau đó đặt tên capability hoặc tên code bên dưới bằng thẻ `<small>`. Ngắt dòng ở khoảng 25 ký tự bằng `<br/>`. Biểu đồ use case làm khác một chút (§8.1). Viết tên phần tử HTML/custom element dưới dạng `&lt;bpb-name&gt;`.
- **Mũi tên**: mũi tên nét liền là một hành động, lời gọi hoặc luồng dữ liệu. Mũi tên nét đứt `-.->` là một sự kiện trình duyệt, hoặc một bước quay ngược về ô trước đó. Gắn nhãn cho mũi tên khi lý do của nó chưa hiển nhiên.
- **Liên kết (Links)**: lệnh `click` phải trỏ tới một file có tồn tại, theo đường dẫn tương đối so với file markdown.
- **Bố cục (Layout)**: xem trước biểu đồ đã render trước khi mở PR, và thử đổi hướng (`LR` hoặc `TD`) nếu thấy khó theo dõi.

Chú giải cho biểu đồ luồng (flowcharts):

```mermaid
flowchart LR
  subgraph hereBox ["Xây dựng trong repo này<br/><small>hereGroup</small>"]
    here["Một phần của capability này<br/><small>here</small>"]
    key["Ô trọng tâm mà biểu đồ<br/>đang nói về<br/><small>key</small>"]
    neighbour["Một capability khác<br/>hoặc module dùng chung<br/><small>neighbour</small>"]
    event(("window<br/><small>event</small>"))
  end

  subgraph outsideBox ["Bên ngoài repo này<br/><small>outsideGroup</small>"]
    outside["Hệ thống khác<br/><small>outside</small>"]
    db[("Cơ sở dữ liệu của nó<br/><small>outside</small>")]
  end

  here -->|một hành động| key
  key --> neighbour
  key -.->|một sự kiện trình duyệt| event
  neighbour --> outside
  outside --> db

  classDef here fill:#e3f0ff,stroke:#2f6fcf,color:#0b2a5c
  classDef key fill:#2f6fcf,stroke:#163d7a,stroke-width:3px,color:#ffffff
  classDef neighbour fill:#ffffff,stroke:#2f6fcf,color:#0b2a5c
  classDef outside fill:#f3f3f3,stroke:#888888,stroke-dasharray:5 5,color:#333333
  classDef event fill:#f3e8ff,stroke:#7e57c2,color:#2e1a5c
  classDef hereGroup fill:none,stroke:#2f6fcf
  classDef outsideGroup fill:none,stroke:#999999,stroke-dasharray:5 5
  class here here
  class key key
  class neighbour neighbour
  class outside,db outside
  class event event
  class hereBox hereGroup
  class outsideBox outsideGroup
```

Chú giải cho biểu đồ ca sử dụng (use case diagrams):

```mermaid
usecase-beta
direction LR
actor person("Một người"):::human
systemBoundary hereBox["Xây dựng trong repo này"]:::hereGroup
  goal("Việc họ làm"):::here
  part["`Một thành phần
*tên trong code*`"]:::here
  main["`Ô trọng tâm của biểu đồ
*tên trong code*`"]:::key
  other["`Một capability khác
*tên trong code*`"]:::neighbour
end
systemBoundary outsideBox["Bên ngoài repo này"]:::outsideGroup
  system["Hệ thống khác"]:::outside
end
person --> goal
person -- "một hành động" --> part
part --> main
main --> other
other --> system
main live@-- "một sự kiện" --> part

classDef human fill:#fff4d6,stroke:#c98a00
classDef here fill:#e3f0ff,stroke:#2f6fcf,color:#0b2a5c
classDef key fill:#2f6fcf,stroke:#163d7a,stroke-width:3px,color:#ffffff
classDef neighbour fill:#ffffff,stroke:#2f6fcf,color:#0b2a5c
classDef outside fill:#f3f3f3,stroke:#888888,stroke-dasharray:5 5,color:#333333
classDef hereGroup fill:none,stroke:#2f6fcf
classDef outsideGroup fill:none,stroke:#999999,stroke-dasharray:5 5
classDef dotted stroke-dasharray:3 3
class live dotted
```

Chú giải cho biểu đồ trạng thái (state diagrams):

```mermaid
stateDiagram-v2
  direction LR
  [*] --> Active
  Active --> Done: hoàn tất tốt đẹp
  Active --> Stopped: dừng hoặc bị hủy
  Stopped --> Active: bắt đầu lại

  classDef active fill:#e3f0ff,stroke:#2f6fcf,color:#0b2a5c
  classDef done fill:#e3f6e8,stroke:#2e8b57,color:#0f3d22
  classDef stopped fill:#fde8e8,stroke:#c0392b,color:#5c1a12
  class Active active
  class Done done
  class Stopped stopped
```

### 8.1 Biểu đồ có con người

[Biểu đồ use case](https://mermaid.ai/open-source/syntax/usecase.html) (`usecase-beta`) là loại duy nhất chúng ta dùng có hình người que, nên mọi biểu đồ có con người đều phải dùng loại này. Nó có hai dạng:

- **Những gì con người làm**: hình bầu dục `("…")`, mỗi hình là một mục tiêu diễn đạt theo lời của người dùng, bắt đầu bằng động từ ("Sửa đơn hàng", chứ không phải "Gọi RPC"). Mỗi hình bầu dục là một user story. Dùng dạng này ở phần mở đầu của `1.requirements.md` khi phục vụ từ hai nhóm người dùng trở lên.
- **Cách hệ thống vận hành**: hình chữ nhật `["…"]`, mỗi hình là một bước hoặc một phần của hệ thống, dùng cho luồng sản phẩm, biểu đồ ngữ cảnh và thành phần.

Trong cả hai dạng, con người luôn đứng bên ngoài mọi `systemBoundary`. Loại biểu đồ này vẫn đang ở trạng thái beta trong Mermaid, nên đoạn văn bản hoặc bảng bên cạnh biểu đồ cũng cần trình bày lại nội dung mà nó thể hiện.

Cú pháp khác với flowchart như sau:

| Để vẽ | Flowchart | Use case diagram |
|---|---|---|
| Một người | Không dùng | `actor chef("Đầu bếp"):::human`. Class này không đặt màu chữ: tên được vẽ trực tiếp lên trang, nên đặt chữ màu tối sẽ bị biến mất trong dark mode |
| Một nhóm | `subgraph`, có thể lồng nhau | `systemBoundary`, chỉ một cấp duy nhất, với tiêu đề đủ ngắn trên một dòng |
| Tên code bên dưới nhãn | `<br/>` và `<small>` | Nhãn Markdown, với tên code viết nghiêng ở dòng thứ hai, như trong chú giải. Thẻ HTML sẽ bị in nguyên văn, và dòng dài sẽ tự động xuống dòng |
| Mũi tên có nhãn | <code>a --&gt;&#124;nhãn&#124; b</code> | `a -- "nhãn" --> b` |
| Mũi tên nét đứt | `a -.-> b` | Đặt tên cho mũi tên, `a live@--> b`, rồi dùng `class live dotted` |
| Cơ sở dữ liệu | Hình trụ `[(…)]` | Hình chữ nhật |
| Liên kết | `click` | Không dùng được: `click` làm biểu đồ không render được. Hãy gắn link tới capability trong đoạn văn hoặc bảng bên cạnh |

Nếu nhãn của hai mũi tên chạm vào nhau, hãy rút gọn một nhãn hoặc đưa nội dung của nó vào bên trong ô mà mũi tên trỏ tới.

## 9. Ngôn ngữ rõ ràng, dễ hiểu (Plain language)

Viết mọi tài liệu bằng ngôn ngữ rõ ràng theo định nghĩa của ISO 24495-1:2023: từ ngữ, cấu trúc và thiết kế rõ ràng đến mức người đọc mục tiêu có thể dễ dàng tìm thấy thứ họ cần, hiểu được những gì họ tìm thấy và sử dụng được thông tin đó. Tiêu chuẩn này có bốn nguyên tắc. Dưới đây là ý nghĩa của từng nguyên tắc đối với tài liệu của chúng ta.

### 9.1 Phù hợp (Relevant): người đọc nhận được đúng thứ họ cần

- **Xác định người đọc trước**: trước khi viết, hãy nêu rõ ai sẽ đọc tài liệu và họ sẽ làm gì với nó. Bản đồ tổng thể dành cho chủ sản phẩm. Spec của một capability dành cho người xây dựng hoặc rà soát capability đó. Góc nhìn kiến trúc dành cho người làm việc xuyên suốt giữa các capability. Những dòng đầu tiên của tài liệu cần nói rõ phạm vi bao phủ và đối tượng đọc.
- **Chỉ đưa những gì họ cần**: chỉ đưa những thông tin người đọc cần cho công việc đó, bỏ qua phần còn lại. Lịch sử thuộc về ADR và git (§1). Chi tiết nằm ở đúng file sở hữu nó (bài kiểm tra tinh chỉnh, §3).

### 9.2 Dễ tìm (Findable): người đọc dễ dàng tìm thấy thứ họ cần

- **Thứ tự giống nhau mỗi lần**: dùng đúng các mục và thứ tự mà file này quy định, để mọi tài liệu cùng loại đều có cách đọc nhất quán.
- **Tiêu đề nói rõ nội dung bên dưới**: người đọc chỉ cần lướt qua các tiêu đề là biết phải tìm ở đâu.
- **Đưa ý chính lên đầu**: áp dụng ở cấp độ cả tài liệu, từng mục và từng đoạn văn.
- **Chọn hình thức phù hợp**: danh sách đánh số cho các bước thực hiện, danh sách gạch đầu dòng cho các lựa chọn, bảng cho những thứ cần so sánh, và biểu đồ khi trực quan hơn văn bản (§8).
- **Để phần phụ sang một bên**: đặt ví dụ, ghi chú phụ và nguồn trích dẫn ở sau phần nội dung chính hoặc trong mục Tài liệu tham khảo, không chèn vào giữa một quy tắc.

### 9.3 Dễ hiểu (Understandable): người đọc dễ dàng hiểu được thứ họ tìm thấy

- **Từ ngữ quen thuộc**: dùng những từ người đọc đã biết. Chỉ dùng một thuật ngữ cho một khái niệm, và ưu tiên thuật ngữ trong Glossary nếu có.
- **Giải thích thuật ngữ một lần**: viết đầy đủ chữ viết tắt và giải thích thuật ngữ chuyên môn ở lần đầu xuất hiện trong tài liệu, hoặc gắn link tới nơi giải thích nó. Bản đồ tổng thể không dùng bất kỳ thuật ngữ kỹ thuật nào (§2.1).
- **Câu ngắn, trực diện**: mỗi câu chủ yếu chỉ chứa một ý. Dùng thể chủ động và nói rõ ai làm gì: "nhà bếp đánh dấu đơn hàng đã sẵn sàng", không viết "đơn hàng được đánh dấu đã sẵn sàng".
- **Các mẫu cố định giữ nguyên cấu trúc**: tiêu chí EARS, kịch bản chất lượng và ADR giữ nguyên cấu trúc mẫu của chúng. Nguyên tắc ngôn ngữ rõ ràng được áp dụng cho phần câu chữ bên trong các mẫu đó.

### 9.4 Dùng được (Usable): người đọc dễ dàng áp dụng thông tin

- **Thử nghiệm với người đọc**: trong PR, một người rà soát không phải tác giả kiểm tra xem họ có thể tìm thấy, hiểu và hành động dựa trên tài liệu mà không cần hỏi tác giả hay không. Với bản đồ tổng thể, người đọc đó là chủ sản phẩm.
- **Coi sự nhầm lẫn là một lỗi (bug)**: khi người đọc phải hỏi một câu mà lẽ ra tài liệu phải trả lời được, hãy sửa lại tài liệu.

## Tài liệu tham khảo

**Mục đích và cấu trúc (§1–2)**
- Living documentation: C. Martraire, *Living Documentation*, Addison-Wesley, 2019. Docs-as-code: [Write the Docs](https://www.writethedocs.org/guide/docs-as-code/).
- User story map: J. Patton, *User Story Mapping*, O'Reilly, 2014.
- Vision statement: G. Moore, *Crossing the Chasm*, tái bản lần 3, HarperBusiness, 2014.
- Diagrams as text: [Mermaid](https://mermaid.js.org/), bao gồm [use case diagrams](https://mermaid.ai/open-source/syntax/usecase.html).
- Bounded context: E. Evans, *Domain-Driven Design*, Addison-Wesley, 2003; [Fowler, BoundedContext](https://martinfowler.com/bliki/BoundedContext.html).
- INVEST: [B. Wake, 2003](https://xp123.com/articles/invest-in-good-stories-and-smart-tasks/).

**Yêu cầu chức năng (§3)**
- [ISO/IEC/IEEE 29148:2018](https://www.iso.org/standard/72089.html), Requirements engineering.
- EARS: A. Mavin và cộng sự, "Easy Approach to Requirements Syntax", RE'09; [alistairmavin.com/ears](https://alistairmavin.com/ears/).
- Given/When/Then: [Fowler](https://martinfowler.com/bliki/GivenWhenThen.html); [Gherkin reference](https://cucumber.io/docs/gherkin/reference/).

**Yêu cầu chất lượng (§4)**
- [ISO/IEC 25010:2023](https://www.iso.org/standard/78176.html), Product quality model.
- Twin Peaks: B. Nuseibeh, "Weaving Together Requirements and Architectures", *IEEE Computer* 34(3), 2001.
- ASRs: L. Chen, M. A. Babar, B. Nuseibeh, ["Characterizing Architecturally Significant Requirements"](https://eprints.lancs.ac.uk/id/eprint/64499), *IEEE Software* 30(2), 2013.
- Quality attribute scenarios: L. Bass, P. Clements, R. Kazman, *Software Architecture in Practice*, tái bản lần 4, Addison-Wesley, 2021.
- Fitness functions: N. Ford, R. Parsons, P. Kua, *Building Evolutionary Architectures*, tái bản lần 2, O'Reilly, 2022.
- [OWASP ASVS](https://owasp.org/www-project-application-security-verification-standard/); STRIDE: A. Shostack, *Threat Modeling*, Wiley, 2014.
- SLOs and error budgets: [Google SRE Book, chương 4](https://sre.google/sre-book/service-level-objectives/).
- [OpenTelemetry](https://opentelemetry.io/docs/specs/otel/); [W3C Trace Context](https://www.w3.org/TR/trace-context/).
- [WCAG 2.2](https://www.w3.org/TR/WCAG22/).

**Thiết kế và quyết định (§5)**
- [C4 model](https://c4model.com/); [arc42](https://arc42.org/), bao gồm [§11 Risks and Technical Debt](https://docs.arc42.org/section-11/).
- [OpenAPI](https://spec.openapis.org/oas/latest.html); [CloudEvents](https://cloudevents.io/); [RFC 9457 Problem Details](https://www.rfc-editor.org/rfc/rfc9457).
- [ISO/IEC/IEEE 42010:2022](https://www.iso.org/standard/74393.html), Architecture description.
- ADRs: [M. Nygard, 2011](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions); [MADR](https://adr.github.io/madr/).

**Thay đổi hệ thống (§6)**
- Delta specs: [OpenSpec](https://github.com/Fission-AI/OpenSpec).
- Nguyên tắc dự án: [AGENTS.md](../AGENTS.md) ([Bản tiếng Việt](../AGENTS.vi.md)).

**Ngôn ngữ rõ ràng (§9)**
- [ISO 24495-1:2023](https://www.iso.org/standard/78907.html), Plain language — Phần 1: Các nguyên tắc và hướng dẫn chung.
