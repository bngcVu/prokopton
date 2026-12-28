# Sequence diagram

Sequence diagram (sơ đồ tuần tự) là sơ đồ tương tác của UML. Nó cho thấy các đối tượng hoặc thành phần gửi message cho nhau theo thứ tự thời gian trong MỘT kịch bản cụ thể. Trục dọc là thời gian (đi từ trên xuống), trục ngang là các bên tham gia.

Trong Architecture Document: C4 cho biết hệ thống gồm gì ([c4-model.md](c4-model.md)), Sequence diagram cho biết các phần gọi nhau theo thứ tự nào. Dynamic diagram của C4 mô tả cùng ý này ở mức container hoặc component.

## 1. Thành phần cơ bản

| Thành phần | Ý nghĩa | Cách vẽ |
|---|---|---|
| Participant / Actor | Bên tham gia: người dùng, class, service, hệ thống ngoài | Hộp (hoặc hình người) ở hàng trên cùng |
| Lifeline | Sự tồn tại của bên đó theo thời gian | Đường nét đứt đi xuống từ participant |
| Activation bar | Khoảng thời gian bên đó đang xử lý (UML 2 gọi là execution specification, không bắt buộc vẽ) | Hình chữ nhật hẹp đặt trên lifeline |
| Message | Lời gọi hoặc tín hiệu giữa hai bên | Mũi tên ngang giữa hai lifeline |
| Return message | Kết quả trả về | Đường nét đứt, đầu mũi tên mở |
| Self message | Bên đó tự gọi chính nó | Mũi tên quay lại cùng lifeline |
| Create / Destroy | Tạo hoặc huỷ đối tượng giữa chừng | Mũi tên tới đầu hộp / dấu X cuối lifeline |

## 2. Các loại message

| Loại | Ký hiệu | Ý nghĩa |
|---|---|---|
| Synchronous | Mũi tên đặc, đầu đóng | Bên gửi chờ kết quả rồi mới đi tiếp (gọi hàm thông thường, REST gọi đồng bộ) |
| Asynchronous | Mũi tên đầu mở | Bên gửi đi tiếp ngay, không chờ (đẩy vào queue, event) |
| Return | Nét đứt, đầu mở | Giá trị hoặc phản hồi trả về |

## 3. Combined fragment (cấu trúc điều khiển)

Là hộp bao quanh một đoạn tương tác, toán tử nằm ở góc trên trái.

| Toán tử | Ý nghĩa | Ví dụ LMS |
|---|---|---|
| alt | Chọn một trong các nhánh (if/else), có điều kiện trong `[ ]` | Thanh toán thành công hoặc thất bại |
| opt | Chỉ chạy nếu điều kiện đúng (if không có else) | Có mã giảm giá thì áp dụng |
| loop | Lặp khi điều kiện còn đúng, hoặc `loop(n)` | Gửi mail cho từng học viên |
| par | Các nhánh chạy song song | Vừa gửi mail vừa ghi log |
| ref | Tham chiếu sang một sơ đồ khác | Tái sử dụng luồng đăng nhập |

## 4. Ví dụ: đăng ký khoá học (LMS)

```mermaid
sequenceDiagram
    actor HV as Học viên
    participant FE as Frontend (React)
    participant API as Backend API
    participant DB as Database
    participant PAY as Cổng thanh toán

    HV->>FE: Bấm "Đăng ký khoá học"
    FE->>API: POST /enrollments
    API->>DB: Kiểm tra khoá học và chỗ trống
    DB-->>API: Thông tin khoá học
    alt Còn chỗ
        API->>PAY: Tạo giao dịch
        PAY-->>API: Kết quả thanh toán
        opt Thanh toán thành công
            API->>DB: Lưu enrollment
            API-)FE: 201 Created
        end
    else Hết chỗ
        API-->>FE: 409 Conflict
    end
    FE-->>HV: Hiển thị kết quả
```

Trong Mermaid: `->>` là message đồng bộ, `-->>` là return, `-)` là bất đồng bộ.

## 5. Cách vẽ từng bước

1. Chọn MỘT kịch bản (use case) cần mô tả, đặt tên rõ.
2. Liệt kê các bên tham gia, xếp từ trái sang phải theo thứ tự xuất hiện.
3. Vẽ luồng chính (happy path) trước, từ trên xuống.
4. Thêm nhánh lỗi và điều kiện bằng alt, opt, loop.
5. Ghi tên message bằng động từ cụ thể, có tham số hoặc endpoint nếu cần.
6. Kiểm tra: mỗi message gọi có return tương ứng không, thứ tự có đúng không.

## 6. Mẹo và lỗi thường gặp

- Một sơ đồ một kịch bản, đừng nhồi nhiều use case.
- Không vẽ hết mọi hàm, chỉ vẽ tương tác quan trọng.
- Dùng tên participant nhất quán với sơ đồ C4 (container, component) để các tài liệu khớp nhau.
- Nhầm mũi tên đồng bộ và bất đồng bộ làm sai ý nghĩa về chờ kết quả.
- Quá nhiều participant (trên khoảng 7 đến 8) thì tách sơ đồ hoặc dùng `ref`.

## 7. So với các sơ đồ khác

| Sơ đồ | Nhấn mạnh |
|---|---|
| Sequence | Thứ tự theo thời gian |
| Communication (collaboration) | Quan hệ giữa các đối tượng, thứ tự đánh số |
| Activity / Flowchart | Luồng công việc, không tập trung vào ai gọi ai |
| C4 Dynamic | Giống sequence nhưng dùng phần tử C4 |

## Công cụ

- Diagram as code: Mermaid (nhúng trong Markdown, GitHub hiển thị được), PlantUML.
- Vẽ tay: draw.io, Lucidchart, Visual Paradigm.

## Câu hỏi tự kiểm tra

1. Lifeline và activation bar khác nhau thế nào?
2. Khi nào dùng mũi tên bất đồng bộ?
3. Khác nhau giữa alt, opt và loop?
4. Vì sao nên dùng tên participant giống sơ đồ C4?
5. Vẽ sequence cho luồng đăng nhập có nhánh sai mật khẩu.

## Nguồn tham khảo

- [UML Sequence Diagrams Reference (uml-diagrams.org)](https://uml-diagrams.org/sequence-diagrams-reference.html)
- [Visual Paradigm: Sequence diagram](https://www.visual-paradigm.com/learning/handbooks/software-design-handbook/sequence-diagram.jsp)
- [Microsoft Learn: Control flow with fragments in UML sequence diagrams](https://learn.microsoft.com/id-id/previous-versions/visualstudio/visual-studio-2012/dd465153(v=vs.110))
- [InformIT: UML sequence diagrams](https://www.informit.com/articles/article.aspx?p=360441&seqNum=5)
- [Mermaid: sequence diagram syntax](https://mermaid.js.org/syntax/sequenceDiagram.html)
