# Đề luyện Sequence diagram và ER diagram

Lý thuyết: [sequence-diagram.md](../../notes/sequence-diagram.md), [er-diagram.md](../../notes/er-diagram.md).
Cách làm: tự vẽ trước (giấy, draw.io hoặc Mermaid), rồi mới đối chiếu gợi ý ở cuối. Mermaid xem trước được trực tiếp trên GitHub hoặc VS Code (extension Markdown Preview Mermaid Support).

## Phần A: Sequence diagram

### A1. Đăng nhập
Học viên nhập email và mật khẩu trên Frontend. Frontend gọi Backend API, API tra Database.
- Đúng mật khẩu: API trả JWT, Frontend lưu token.
- Sai mật khẩu: API trả 401, Frontend hiện lỗi.

Yêu cầu: dùng `alt`; ghi rõ endpoint và mã trạng thái.

### A2. Nộp bài tập
Học viên nộp file. Frontend gửi file lên API, API lưu file vào Storage, ghi bản ghi vào Database, rồi đẩy job chấm bài vào Message queue và trả 202 Accepted ngay. Worker lấy job, chấm, ghi điểm vào Database và gửi email thông báo.

Yêu cầu: phân biệt message đồng bộ và bất đồng bộ; Worker chạy sau khi API đã trả lời.

### A3. Gửi thông báo hàng loạt
Giảng viên đăng thông báo cho cả lớp. API lấy danh sách học viên, với từng người gửi email; đồng thời ghi log hệ thống.

Yêu cầu: dùng `loop` và `par`.

### A4. Thanh toán có mã giảm giá
Học viên thanh toán khoá học. Nếu có mã giảm giá thì API kiểm tra mã. Sau đó gọi cổng thanh toán; thành công thì kích hoạt enrollment, thất bại thì báo lỗi và không lưu gì.

Yêu cầu: dùng `opt` và `alt`.

### A5. Nối với C4
Chọn một luồng ở trên, đối chiếu tên participant với sơ đồ C4 mức Container của LMS (Frontend, Backend API, Database, Message queue, Worker). Ghi lại chỗ nào chưa khớp.

## Phần B: ER diagram

### B1. Quiz
Thiết kế ER cho chức năng làm bài kiểm tra: Quiz thuộc một Course; Quiz có nhiều Question; Question có nhiều Answer lựa chọn, trong đó có đáp án đúng; học viên có nhiều lần làm bài (Attempt) cho một Quiz và mỗi Attempt lưu đáp án đã chọn cho từng Question.

Yêu cầu: xác định PK, FK, cardinality, bảng trung gian nếu cần.

### B2. Gamification (liên hệ game center)
Học viên nhận điểm (Point) khi hoàn thành bài; có huy hiệu (Badge) cấp khi đạt điều kiện; bảng xếp hạng theo khoá học.

Yêu cầu: vẽ ER; Badge và User là quan hệ N-N, nhớ lưu thời điểm nhận huy hiệu.

### B3. Từ ER sang SQL
Viết `CREATE TABLE` cho B1 với đủ PK, FK, UNIQUE, CHECK. Chạy thử bằng SQLite và kiểm tra: chèn trùng khoá bị từ chối, FK sai bị từ chối. Tham khảo cách làm ở [lms-schema.sql](lms-schema.sql).

### B4. Tìm lỗi
Bảng `course` có cột `student_ids` chứa chuỗi "1,5,9". Nêu lý do thiết kế này sai (vi phạm chuẩn nào) và sửa lại bằng ER.

### B5. Câu hỏi lý thuyết
1. Khi nào quan hệ 1-1 nên gộp thành một bảng?
2. `lesson` là thực thể yếu, khoá của nó gồm gì?
3. Đọc `USER ||--o{ ENROLLMENT` bằng lời.

## Gợi ý đáp án

### A1 (đăng nhập)

```mermaid
sequenceDiagram
    actor HV as Học viên
    participant FE as Frontend
    participant API as Backend API
    participant DB as Database

    HV->>FE: Nhập email, mật khẩu
    FE->>API: POST /auth/login
    API->>DB: Tìm user theo email
    DB-->>API: User và mật khẩu đã băm
    alt Mật khẩu đúng
        API-->>FE: 200 OK, JWT
        FE-->>HV: Vào trang chủ
    else Mật khẩu sai
        API-->>FE: 401 Unauthorized
        FE-->>HV: Hiện lỗi
    end
```

### A2 (nộp bài, có bất đồng bộ)

```mermaid
sequenceDiagram
    actor HV as Học viên
    participant FE as Frontend
    participant API as Backend API
    participant ST as Storage
    participant DB as Database
    participant Q as Message queue
    participant W as Worker
    participant EM as Hệ thống Email

    HV->>FE: Nộp bài
    FE->>API: POST /submissions (file)
    API->>ST: Lưu file
    API->>DB: Ghi submission (PENDING)
    API-)Q: Đẩy job chấm bài
    API-->>FE: 202 Accepted
    FE-->>HV: Đang chấm
    Q-)W: Giao job
    W->>DB: Ghi điểm
    W->>EM: Gửi email kết quả
```

### A3 (loop và par)

```mermaid
sequenceDiagram
    actor GV as Giảng viên
    participant API as Backend API
    participant DB as Database
    participant EM as Hệ thống Email

    GV->>API: POST /announcements
    API->>DB: Lấy danh sách học viên
    DB-->>API: Danh sách
    par Gửi email
        loop Với từng học viên
            API->>EM: Gửi email
        end
    and Ghi log
        API->>DB: Ghi log thông báo
    end
    API-->>GV: 200 OK
```

### A4 (opt và alt)

```mermaid
sequenceDiagram
    actor HV as Học viên
    participant API as Backend API
    participant DB as Database
    participant PAY as Cổng thanh toán

    HV->>API: POST /payments (courseId, mã giảm giá?)
    opt Có mã giảm giá
        API->>DB: Kiểm tra mã
        DB-->>API: Phần trăm giảm
    end
    API->>PAY: Tạo giao dịch
    alt Thành công
        PAY-->>API: SUCCESS
        API->>DB: Kích hoạt enrollment
        API-->>HV: 200 OK
    else Thất bại
        PAY-->>API: FAILED
        API-->>HV: 402 Payment Required
    end
```

### B1 (Quiz)

```mermaid
erDiagram
    COURSE ||--o{ QUIZ : "có"
    QUIZ ||--o{ QUESTION : "gồm"
    QUESTION ||--|{ ANSWER : "có lựa chọn"
    USER ||--o{ ATTEMPT : "làm"
    QUIZ ||--o{ ATTEMPT : "được làm"
    ATTEMPT ||--o{ ATTEMPT_ANSWER : "ghi"
    QUESTION ||--o{ ATTEMPT_ANSWER : "được trả lời"
    ANSWER ||--o{ ATTEMPT_ANSWER : "được chọn"

    QUIZ {
        int quiz_id PK
        int course_id FK
        string title
    }
    QUESTION {
        int question_id PK
        int quiz_id FK
        string content
    }
    ANSWER {
        int answer_id PK
        int question_id FK
        string content
        boolean is_correct
    }
    ATTEMPT {
        int attempt_id PK
        int user_id FK
        int quiz_id FK
        datetime started_at
        int score
    }
    ATTEMPT_ANSWER {
        int attempt_id PK, FK
        int question_id PK, FK
        int answer_id FK
    }
```

### B2 (gợi ý)
Bảng `point_log(user_id, course_id, points, reason, created_at)`; `badge(badge_id, name, rule)`; `user_badge(user_id, badge_id, awarded_at)` với PK kép. Bảng xếp hạng là truy vấn `SUM(points)` nhóm theo user trong một course, không cần bảng riêng.

### B4 (gợi ý)
Cột `student_ids` chứa nhiều giá trị nên vi phạm 1NF (giá trị phải nguyên tử), không dùng được FK và khó truy vấn. Sửa bằng bảng trung gian `enrollment(user_id, course_id)`.

### B5 (gợi ý)
1. Khi hai bảng luôn đi cùng nhau và không có lý do tách (về bảo mật, kích thước, vòng đời).
2. Khoá của `lesson` gồm `course_id` (mượn từ cha) và `lesson_no`.
3. Một user có thể có không hoặc nhiều enrollment; mỗi enrollment thuộc đúng một user.
