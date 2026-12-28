# C4 model: sơ đồ kế hoạch học 28/12

## Tổng quan
- C4 là gì
  - Cách mô tả kiến trúc phần mềm bằng chuỗi sơ đồ theo mức phóng to
  - Do Simon Brown đề xuất, xây trên UML và mô hình 4+1 view
  - Ví dụ Google Maps: thành phố, khu phố, toà nhà
  - Không phụ thuộc ký hiệu, không phụ thuộc công cụ
- Vị trí trong Architecture Document
  - C4 models: cấu trúc tĩnh
  - Sequence diagram: thứ tự gọi nhau
  - ER diagram: cấu trúc dữ liệu
  - Components: Frontend, Backend

## Lớp trừu tượng
- Quan hệ chứa nhau
  - Person dùng Software system
  - Software system chứa Container
  - Container chứa Component
  - Component được cài đặt bởi Code element
- Person
  - Người dùng hoặc vai trò dùng hệ thống
  - Ví dụ: học viên, giảng viên, admin
- Software system
  - Mức cao nhất, mang lại giá trị cho người dùng
  - Có thể là hệ thống của mình hoặc hệ thống bên ngoài
- Container
  - Ứng dụng hoặc nơi lưu dữ liệu, chạy và triển khai độc lập
  - Ví dụ: web app, mobile app, API, database, message queue
  - Không phải Docker container
- Component
  - Nhóm chức năng liên quan sau một interface, nằm trong container
  - Không triển khai riêng được
- Code element
  - Class, interface, function, bảng database

## Mức 1: System Context
- Phạm vi: một hệ thống
- Phần tử: Person và các software system khác
- Người đọc: mọi người, kể cả không làm kỹ thuật
- Cách vẽ
  - Hệ thống là một hộp duy nhất ở giữa
  - Xung quanh là người dùng và hệ thống bên ngoài
  - Không ghi công nghệ, giao thức, chi tiết bên trong
- Câu hỏi trả lời
  - Hệ thống làm gì
  - Ai dùng
  - Nối với hệ thống nào
- Ví dụ LMS
  - Học viên, giảng viên, admin dùng LMS
  - LMS gửi thông báo qua hệ thống Email
  - LMS thu học phí qua cổng Thanh toán
  - LMS đăng nhập qua Identity provider

## Mức 2: Container
- Phạm vi: một hệ thống
- Phần tử: Person, software system, container
- Người đọc: dev, architect, DevOps, product
- Cách vẽ
  - Phóng to vào hệ thống, thấy các khối chạy được và nơi lưu dữ liệu
  - Mỗi container ghi tên, loại, công nghệ
  - Mũi tên ghi giao tiếp: HTTPS/JSON, SQL, queue
- Đặc điểm
  - Mức dùng nhiều nhất khi nói chuyện kiến trúc
  - Thể hiện các quyết định công nghệ lớn
- Ví dụ LMS
  - Single-page app (React) gọi Backend API (Java) qua REST/JSON
  - Backend API đọc ghi Database (PostgreSQL)
  - Backend API đẩy job vào Message queue
  - Worker lấy job và gọi hệ thống Email

## Mức 3: Component
- Phạm vi: một container
- Phần tử: component cùng container và system xung quanh
- Người đọc: dev, architect
- Cách vẽ
  - Phóng to vào một container, thường là API hoặc backend
  - Chia thành các thành phần có trách nhiệm rõ
  - Mũi tên cho biết component nào gọi component nào
- Ví dụ trong Backend API
  - CourseController
  - EnrollmentService
  - PaymentGatewayClient
  - CourseRepository
- Liên hệ bài đã học
  - N-tiers: controller, service, repository
  - Modular monolithic: mỗi module là nhóm component
  - SOLID: phụ thuộc qua interface
- Chỉ vẽ cho container đủ phức tạp

## Mức 4: Code
- Phạm vi: một component
- Phần tử: class, interface
- Người đọc: dev đang code phần đó
- Cách vẽ
  - UML class diagram hoặc ER diagram
  - Thường sinh tự động từ IDE
- Đặc điểm
  - Tuỳ chọn, hay bị bỏ qua
  - Code đổi nhanh nên sơ đồ dễ lỗi thời
- Liên hệ practice
  - Design pattern: Strategy, Factory, Singleton
  - SOLID

## Sơ đồ bổ trợ
- System Landscape
  - Xem nhiều hệ thống trong tổ chức
  - Là System Context không tập trung vào một hệ thống
- Dynamic
  - Mô tả một luồng chạy lúc runtime
  - Mũi tên đánh số thứ tự
  - Tương tự sequence diagram
- Deployment
  - Hệ thống đặt lên hạ tầng nào trong một môi trường
  - Môi trường: production, staging, dev
  - Phần tử: deployment node, instance của system và container
  - Dựa trên UML deployment diagram

## Ký hiệu và quy tắc vẽ
- Tiêu đề nói rõ loại và phạm vi
  - Ví dụ: System Context diagram for LMS
- Có chú thích (legend) giải thích hình, màu, đường nét
- Mỗi phần tử có tên, loại, mô tả ngắn
- Container và component ghi thêm công nghệ
- Mỗi mũi tên có nhãn: giao tiếp gì, hướng nào
- Từ viết tắt ai đọc cũng hiểu hoặc giải thích trong legend
- Mỗi sơ đồ chỉ một mức trừu tượng

## Lỗi thường gặp
- Trộn mức
  - Class trong sơ đồ context
  - Bảng database trong context
- Quá chi tiết
  - Container diagram có hàng chục hộp
  - Cách tránh: tách sơ đồ hoặc xuống mức component
- Thiếu tiêu đề, legend, nhãn mũi tên
- Sơ đồ lỗi thời
  - Cập nhật khi kiến trúc đổi
  - Dùng code review làm lúc nhắc
- Nhầm container với Docker container

## Công cụ
- Vẽ tay
  - draw.io (có thư viện hình C4)
  - Lucidchart
  - Visual Paradigm
- Diagram as code
  - Structurizr DSL: tách model khỏi view, xuất PlantUML, Mermaid, PNG, HTML
  - C4-PlantUML: miễn phí, khó chỉnh vị trí khi phức tạp
  - Mermaid: nhúng trong Markdown
  - Không tự cập nhật khi kiến trúc đổi

## Cách áp dụng
- Bắt đầu từ mức 1, đi sâu khi cần
- Phần lớn hệ thống chỉ cần mức 1 và 2
- Mức 3 cho container phức tạp
- Kết hợp Dynamic, Deployment, ER khi cần
- Bài tập: vẽ mức 1 và 2 cho LMS
