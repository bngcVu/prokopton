# C4 model

C4 là cách mô tả kiến trúc phần mềm bằng một chuỗi sơ đồ theo mức phóng to, do Simon Brown đề xuất, xây trên UML và mô hình 4+1 view (giai đoạn 2006 đến 2011). Hay được ví như Google Maps: xem cả thành phố, rồi phóng vào khu phố, rồi vào từng toà nhà. Mỗi mức hợp với một nhóm người đọc khác nhau.

Đặc điểm: không phụ thuộc ký hiệu và không phụ thuộc công cụ (notation independent, tooling independent). Có thể vẽ bằng draw.io, PlantUML, Mermaid, Structurizr hoặc vẽ tay.

Nằm trong nhánh "Architecture Document" cùng Sequence diagram, ER diagram và Components (xem [architecture-api-mindmap.md](architecture-api-mindmap.md)).

## 1. Bốn lớp trừu tượng (abstractions)

C4 gọi là "4 C" vì có 4 cấp phần tử tĩnh, cấp trên chứa cấp dưới:

```
Person ──dùng──> Software system
Software system chứa nhiều Container
Container chứa nhiều Component
Component được cài đặt bởi các Code element (class, interface, function)
```

| Phần tử | Định nghĩa |
|---|---|
| Person | Người dùng hoặc vai trò dùng hệ thống (học viên, admin, ...) |
| Software system | Mức cao nhất, thứ mang lại giá trị cho người dùng. Gồm nhiều container. Có thể là hệ thống của mình hoặc hệ thống bên ngoài |
| Container | Ứng dụng hoặc nơi lưu dữ liệu, chạy và triển khai độc lập được. Ví dụ: web app, mobile app, API, database, message queue, file system. KHÔNG phải Docker container |
| Component | Nhóm chức năng liên quan nằm sau một interface rõ ràng, nằm trong một container. Không triển khai riêng được, chỉ là phân chia bên trong container |
| Code element | Class, interface, function, bảng database... cài đặt component |

Điểm hay nhầm: container là ranh giới chạy hoặc lưu trữ (process, database), không phải ranh giới code.

## 2. Bốn sơ đồ chính

| Mức | Sơ đồ | Phạm vi | Phần tử chính | Người đọc |
|---|---|---|---|---|
| 1 | System Context | Một hệ thống | Person, các software system khác | Cả người không làm kỹ thuật |
| 2 | Container | Một hệ thống | Person, software system, container | Dev, architect, DevOps, product |
| 3 | Component | Một container | Component (cùng container và system xung quanh) | Dev, architect |
| 4 | Code | Một component | Class, interface | Dev đang code phần đó |

Phần "Người đọc" của mức 2 đến 4 lấy từ tóm tắt của bên thứ ba (IcePanel), không phải từ trang chính thức.

### Mức 1: System Context

- Hệ thống đang vẽ là một hộp duy nhất ở giữa.
- Xung quanh là người dùng và các hệ thống bên ngoài mà nó nối tới.
- Không ghi công nghệ, giao thức hay chi tiết bên trong.
- Câu hỏi: hệ thống làm gì, ai dùng, nối với ai?
- Ví dụ LMS: Học viên, Giảng viên, Admin dùng LMS. LMS gửi thông báo qua hệ thống Email, thu học phí qua cổng Thanh toán, đăng nhập qua Identity provider.

### Mức 2: Container

- Phóng to vào hệ thống, thấy các khối chạy được và nơi lưu dữ liệu.
- Mỗi container ghi rõ tên, loại, công nghệ (ví dụ "Spring Boot API", "PostgreSQL"); hướng dẫn chính thức yêu cầu container và component đều có công nghệ.
- Mũi tên ghi giao tiếp: HTTPS/JSON, SQL, gọi bất đồng bộ qua queue...
- Đây là mức dùng nhiều nhất khi nói chuyện kiến trúc, vì thể hiện các quyết định công nghệ lớn.
- Ví dụ LMS: Single-page app (React) gọi Backend API (Java) qua REST/JSON; API đọc ghi Database (PostgreSQL); API đẩy job gửi mail vào Message queue; Worker lấy job và gọi hệ thống Email.

### Mức 3: Component

- Phóng to vào MỘT container (thường là API hoặc backend), chia thành các thành phần có trách nhiệm rõ.
- Ví dụ trong Backend API: CourseController, EnrollmentService, PaymentGatewayClient, CourseRepository; mũi tên cho biết ai gọi ai.
- Liên hệ bài đã học: N-tiers (controller, service, repository), Modular monolithic (mỗi module là một nhóm component), SOLID (phụ thuộc qua interface).
- Chỉ vẽ cho container nào đủ phức tạp, không cần vẽ cho mọi container.

### Mức 4: Code

- Phóng to vào một component, thể hiện class, interface và quan hệ (thường là UML class diagram hoặc ER diagram).
- Mức này tuỳ chọn. Code thay đổi nhanh nên sơ đồ dễ lỗi thời; nhiều nhóm bỏ qua và dùng chính code, hoặc sinh tự động từ IDE.
- Liên hệ [practice/](../practice/README.md): các bài design pattern (Strategy, Factory...) chính là cấu trúc ở mức này.

## 3. Sơ đồ bổ trợ (supporting diagrams)

Bốn sơ đồ chính chỉ cho thấy cấu trúc tĩnh của MỘT hệ thống. Ba sơ đồ bổ trợ:

| Sơ đồ | Dùng để | Ghi chú |
|---|---|---|
| System Landscape | Xem nhiều hệ thống trong một tổ chức | Thực chất là System Context nhưng không tập trung vào một hệ thống cụ thể |
| Dynamic | Mô tả một luồng chạy lúc runtime, các phần gọi nhau theo thứ tự đánh số | Tương tự sequence diagram, dùng chung phần tử với container hoặc component |
| Deployment | Hệ thống được đặt lên hạ tầng nào trong một môi trường (production, staging, dev) | Dựa trên UML deployment diagram; gồm deployment node, instance của software system và container |

Ý nghĩa với Architecture Document: C4 trả lời "hệ thống gồm gì"; Sequence/Dynamic trả lời "chạy theo thứ tự nào"; ER trả lời "dữ liệu tổ chức ra sao" (xem [database-design-mindmap.md](database-design-mindmap.md)); Deployment trả lời "chạy ở đâu".

## 4. Ký hiệu và quy tắc vẽ

C4 không áp đặt hình dạng hay màu, nhưng hướng dẫn chính thức khuyên:

- Mỗi sơ đồ có tiêu đề nói rõ loại và phạm vi, ví dụ "System Context diagram for LMS".
- Có chú thích (key/legend) giải thích hình dạng, màu, đường nét, viền.
- Mỗi phần tử có tên, loại (Person, Software System, Container, Component) và mô tả ngắn; container và component ghi thêm công nghệ.
- Mỗi mũi tên (quan hệ) có nhãn nói rõ giao tiếp gì và hướng nào; nên ghi cả công nghệ hoặc giao thức.
- Từ viết tắt phải ai đọc cũng hiểu, hoặc giải thích trong legend.
- Mỗi sơ đồ chỉ nói ở một mức trừu tượng.

## 5. Lỗi thường gặp

| Lỗi | Hậu quả | Cách tránh |
|---|---|---|
| Trộn mức (class trong sơ đồ context, bảng database trong context) | Sơ đồ khó hiểu | Mỗi sơ đồ một mức |
| Quá chi tiết (container diagram có hàng chục hộp) | Thành bản liệt kê code | Tách thành nhiều sơ đồ, hoặc xuống mức component |
| Không có tiêu đề, legend, nhãn mũi tên | Người đọc phải đoán | Dùng checklist ở mục 4 |
| Sơ đồ lỗi thời | Gây hiểu sai hơn là không có | Cập nhật khi kiến trúc đổi, lấy code review làm lúc nhắc |
| Dùng từ "container" nhầm là Docker | Hiểu sai ranh giới | Container ở đây là thứ chạy hoặc lưu dữ liệu độc lập |

## 6. Công cụ

- Vẽ tay: draw.io (có thư viện hình C4), Lucidchart, Visual Paradigm.
- Diagram as code, cho phép đưa vào Git và review như code:
  - Structurizr (DSL): tách model khỏi view, một model sinh nhiều sơ đồ, xuất ra PlantUML, Mermaid, PNG/SVG, HTML.
  - C4-PlantUML: thư viện PlantUML, miễn phí, nhưng khi sơ đồ phức tạp thì khó chỉnh vị trí.
  - Mermaid: có cú pháp C4 để nhúng trong Markdown.
- Diagram as code giảm công sức nhưng không tự cập nhật: kiến trúc đổi vẫn phải sửa file mô tả.

## 7. Tóm tắt nhanh

- Bắt đầu từ mức 1, đi sâu khi cần. Phần lớn hệ thống chỉ cần mức 1 và 2, thêm mức 3 cho container phức tạp.
- Mức 4 thường bỏ qua hoặc sinh tự động.
- Luôn kèm tiêu đề, legend, nhãn mũi tên.
- Kết hợp Dynamic, Deployment, ER khi cần thể hiện hành vi, hạ tầng, dữ liệu.

## Câu hỏi tự kiểm tra

1. Vì sao mức Context không ghi công nghệ?
2. "Container" trong C4 khác Docker container thế nào? Database có phải container không?
3. Component khác container ở điểm nào (triển khai độc lập được hay không)?
4. Khi nào nên dừng ở mức 2, khi nào cần vẽ tiếp mức 3, vì sao mức 4 hay bị bỏ?
5. System Landscape khác System Context ra sao?
6. Dynamic diagram khác sequence diagram thế nào, khi nào dùng cái nào?
7. Vẽ thử mức 1 và mức 2 cho hệ thống LMS ở [interactive-lms-game-center.md](interactive-lms-game-center.md).

## Nguồn tham khảo

- [c4model.com (trang chính thức của Simon Brown)](https://c4model.com/)
- [Abstractions](https://c4model.com/abstractions), [Notation](https://c4model.com/diagrams/notation), [Review checklist](https://c4model.com/diagrams/checklist), [FAQ](https://c4model.com/diagrams/faq)
- [System landscape diagram](https://c4model.com/diagrams/system-landscape), [Deployment diagram](https://c4model.com/diagrams/deployment)
- [InfoQ: The C4 architecture model](https://www.infoq.com/articles/c4-architecture-model/)
- [Wikipedia: C4 model](https://en.wikipedia.org/wiki/C4_model)
- [Structurizr: Why "as code"?](https://docs.structurizr.com/as-code)
- [IcePanel: Visualizing software architecture with the C4 model](https://dev.to/icepanel/visualizing-software-architecture-with-the-c4-model-54e7)
