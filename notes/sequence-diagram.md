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

## 8. Combined fragment mở rộng

Ngoài alt, opt, loop, par, ref ở mục 3, UML còn các toán tử sau (theo tài liệu IBM và Microsoft về interaction operator):

| Toán tử | Ý nghĩa |
|---|---|
| break | Nếu guard đúng thì chạy nhánh này và BỎ QUA phần còn lại của khối bao ngoài. Hợp để vẽ xử lý lỗi, thoát sớm |
| critical | Vùng găng: tại một thời điểm chỉ một luồng được chạy đoạn này |
| neg | Chuỗi tương tác này KHÔNG được xảy ra (mô tả hành vi bị cấm) |
| assert | Chỉ chuỗi này là hợp lệ |
| seq | Sắp xếp yếu: chỉ giữ thứ tự trên cùng một lifeline |
| consider / ignore | Chỉ xét hoặc bỏ qua một số message nhất định |
| else | Không phải toán tử riêng, là guard của nhánh còn lại trong alt |

Ghi chú: par nghĩa là các sự kiện của các nhánh có thể xen kẽ nhau.
Phần dưới đây là kiến thức chung của tôi, chưa kiểm chứng bằng tài liệu chính thức:
- ref (interaction use) cho phép gọi lại một sơ đồ đã vẽ ở nơi khác, như "gọi hàm" cho sơ đồ.
- Found message là message gửi tới mà không rõ bên gửi (chấm đặc ở đầu); lost message là message gửi đi mà không có bên nhận (chấm đặc ở cuối).
- State invariant là điều kiện phải đúng tại một điểm trên lifeline, vẽ trong ngoặc nhọn.

## 9. Cú pháp Mermaid cần nhớ

| Mục đích | Cú pháp |
|---|---|
| Khai báo | `participant API as Backend API`, `actor HV as Học viên` |
| Message đồng bộ | `A->>B: nội dung` |
| Return | `B-->>A: kết quả` |
| Bất đồng bộ | `A-)B: nội dung` |
| Message không có đầu mũi tên | `A->B`, `A-->B` |
| Message thất bại (dấu x) | `A-xB`, `A--xB` |
| Đánh số tự động | `autonumber` ở đầu |
| Activation | `activate B` và `deactivate B`, hoặc `A->>+B` và `B-->>-A` |
| Ghi chú | `Note right of B: nội dung`, `Note over A,B: nội dung` |
| Tạo, huỷ | `create participant X`, `destroy X` |
| Nhóm tô màu | `rect rgb(240,240,255)` ... `end` |
| Khối | `alt/else`, `opt`, `loop`, `par/and`, `critical/option`, `break` ... `end` |
| Gom participant | `box Backend` ... `end` |

Ví dụ dùng `autonumber`, activation, `Note`:

```mermaid
sequenceDiagram
    autonumber
    actor HV as Học viên
    participant API as Backend API
    participant DB as Database

    HV->>+API: GET /courses/1
    API->>+DB: SELECT course
    DB-->>-API: Dữ liệu khoá học
    Note right of API: Cache kết quả 60 giây
    API-->>-HV: 200 OK
```

## 10. Mẫu tương tác thường gặp trong hệ thống thật

### 10.1. Timeout và thử lại khi gọi hệ thống ngoài

```mermaid
sequenceDiagram
    participant API as Backend API
    participant PAY as Cổng thanh toán

    loop Tối đa 3 lần
        API->>PAY: Tạo giao dịch
        alt Phản hồi trong 5 giây
            PAY-->>API: Kết quả
            Note over API: Thoát vòng lặp
        else Quá thời gian chờ
            Note over API: Chờ rồi thử lại
        end
    end
```

### 10.2. Webhook (hệ thống ngoài gọi ngược lại)

```mermaid
sequenceDiagram
    actor HV as Học viên
    participant API as Backend API
    participant PAY as Cổng thanh toán
    participant DB as Database

    HV->>API: Bắt đầu thanh toán
    API->>PAY: Tạo giao dịch
    PAY-->>API: URL thanh toán
    API-->>HV: Chuyển hướng sang cổng
    HV->>PAY: Nhập thẻ, xác nhận
    PAY-)API: Webhook: giao dịch thành công
    API->>DB: Cập nhật enrollment ACTIVE
    API-->>PAY: 200 OK
```

### 10.3. Làm mới token

```mermaid
sequenceDiagram
    participant FE as Frontend
    participant API as Backend API

    FE->>API: GET /courses (access token cũ)
    API-->>FE: 401 Unauthorized
    FE->>API: POST /auth/refresh (refresh token)
    alt Refresh token còn hạn
        API-->>FE: Access token mới
        FE->>API: GET /courses (token mới)
        API-->>FE: 200 OK
    else Hết hạn
        API-->>FE: 401, yêu cầu đăng nhập lại
    end
```

### 10.4. Các mẫu khác (kiến thức chung)

| Mẫu | Ý chính khi vẽ |
|---|---|
| Request-response đồng bộ | Mũi tên đặc kèm return; bên gọi bị chặn chờ |
| Hàng đợi (queue) | Gửi bằng mũi tên bất đồng bộ, consumer nhận sau; API trả lời sớm |
| Event / publish-subscribe | Một bên phát event, nhiều bên nhận độc lập, dùng `par` |
| Saga (giao dịch phân tán) | Chuỗi bước, mỗi bước có bước bù (compensation) nếu lỗi, dùng `alt` hoặc `break` |

## 11. Từ sequence diagram sang code

Mỗi mũi tên thường tương ứng một lời gọi hàm hoặc request:

| Trên sơ đồ | Trong code |
|---|---|
| Frontend gọi API: `POST /enrollments` | Một method trong Controller |
| API gọi API nội bộ | Controller gọi Service |
| API gọi Database | Service gọi Repository |
| Return | Giá trị trả về hoặc HTTP response |
| alt | if/else hoặc xử lý exception |
| loop | for, while |
| Mũi tên bất đồng bộ | Gửi message vào queue, `@Async`, event |

Dùng như vậy, sơ đồ giúp kiểm tra thiết kế trước khi code (đúng tầng không, có gọi vòng không) và làm tài liệu cho API (xem OpenAPI trong [architecture-api-mindmap.md](architecture-api-mindmap.md)).

## 12. Cách đọc một sơ đồ lạ

1. Đọc tiêu đề để biết kịch bản nào.
2. Nhìn hàng participant: ai tham gia, loại nào (người, UI, service, database).
3. Đi từ trên xuống, theo từng mũi tên, tự nói ra: "A gọi B để làm gì".
4. Chú ý các khối alt, opt, loop: đâu là nhánh chính, đâu là nhánh lỗi.
5. Chú ý chỗ bất đồng bộ: sau đó ai tiếp tục chạy.
6. Kiểm tra bất thường: mũi tên không có return, bên nhận không có trong C4.

## 13. Tiêu chí một sơ đồ tốt

- Có tiêu đề, một kịch bản, vừa trang.
- Participant khớp tên với C4, thứ tự trái sang phải theo thứ tự xuất hiện.
- Tên message là động từ, có endpoint hoặc tham số chính.
- Có đủ nhánh lỗi quan trọng (không chỉ happy path).
- Phân biệt đúng đồng bộ và bất đồng bộ.
- Không vẽ quá chi tiết đến từng hàm private.

## Câu hỏi tự kiểm tra

1. Lifeline và activation bar khác nhau thế nào?
2. Khi nào dùng mũi tên bất đồng bộ?
3. Khác nhau giữa alt, opt và loop?
4. Vì sao nên dùng tên participant giống sơ đồ C4?
5. Vẽ sequence cho luồng đăng nhập có nhánh sai mật khẩu.
6. Khi nào dùng `break` thay vì `alt`?
7. Vẽ luồng thanh toán có timeout và thử lại 3 lần.
8. Đọc một sơ đồ lạ theo 6 bước ở mục 12.

## Nguồn tham khảo

- [UML Sequence Diagrams Reference (uml-diagrams.org)](https://uml-diagrams.org/sequence-diagrams-reference.html)
- [Visual Paradigm: Sequence diagram](https://www.visual-paradigm.com/learning/handbooks/software-design-handbook/sequence-diagram.jsp)
- [Microsoft Learn: Control flow with fragments in UML sequence diagrams](https://learn.microsoft.com/id-id/previous-versions/visualstudio/visual-studio-2012/dd465153(v=vs.110))
- [InformIT: UML sequence diagrams](https://www.informit.com/articles/article.aspx?p=360441&seqNum=5)
- [Mermaid: sequence diagram syntax](https://mermaid.js.org/syntax/sequenceDiagram.html)
- [IBM: Interaction operators in sequence diagrams](https://ibm.com/docs/SSRTLW_9.6.0/com.ibm.xtools.sequence.doc/topics/rinteracoperate.html)
- [IBM: Combined fragments in sequence diagrams](https://www.ibm.com/docs/en/SS8PJ7_9.5.0/com.ibm.xtools.sequence.doc/topics/ccombfrag_v.html)
