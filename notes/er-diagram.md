# ER diagram

ER diagram (Entity Relationship diagram) mô tả cấu trúc dữ liệu: có những thực thể nào, thuộc tính gì, liên kết với nhau ra sao. Là bước thiết kế trước khi tạo bảng trong database. Liên quan trực tiếp tới [database-design-mindmap.md](database-design-mindmap.md) (normalization) và mức Code của C4 ([c4-model.md](c4-model.md)).

## 1. Thành phần

| Thành phần | Ý nghĩa | Ví dụ LMS |
|---|---|---|
| Entity (thực thể) | Đối tượng cần lưu dữ liệu, thành một bảng | User, Course, Enrollment |
| Attribute (thuộc tính) | Thông tin của thực thể, thành một cột | Course.title, User.email |
| Relationship (quan hệ) | Liên kết giữa các thực thể | User đăng ký Course |
| Primary key (PK) | Khoá xác định duy nhất một dòng | user_id |
| Foreign key (FK) | Cột trỏ tới PK của bảng khác | enrollment.course_id |
| Cardinality | Số lượng bên này liên kết với bên kia | 1-1, 1-N, N-N |
| Participation | Bắt buộc hay tuỳ chọn tham gia quan hệ | Course có thể chưa có học viên nào |

Các loại thuộc tính: đơn giản và phức hợp (address gồm street, city), đơn trị và đa trị, suy diễn (age tính từ birth_date), khoá.

## 2. Cardinality

| Loại | Ý nghĩa | Cách hiện thực |
|---|---|---|
| 1-1 | Một bên chỉ liên kết với một bên kia | FK có ràng buộc UNIQUE, hoặc gộp bảng |
| 1-N | Một bên liên kết nhiều bên kia | FK nằm ở bảng phía "nhiều" |
| N-N | Hai bên cùng liên kết nhiều bên kia | Bảng trung gian (junction table) chứa FK của cả hai, thường là khoá chính kép |

Ví dụ: một Course có nhiều Lesson (1-N, `lesson.course_id`). Một User đăng ký nhiều Course và một Course có nhiều User (N-N) nên cần bảng `enrollment`.

## 3. Hai kiểu ký hiệu

| Kiểu | Đặc điểm |
|---|---|
| Chen | Thực thể là hình chữ nhật, thuộc tính là hình elip, quan hệ là hình thoi. Hợp để học khái niệm |
| Crow's foot (chân chim) | Gọn hơn, "nhiều" vẽ bằng chân chim; vòng tròn là 0, gạch là 1. Phổ biến trong thực tế, draw.io và Mermaid dùng kiểu này |

Crow's foot: `||` đúng một, `o|` không hoặc một, `}o` không hoặc nhiều, `}|` một hoặc nhiều.

## 4. Thực thể yếu (weak entity)

Không tự xác định được bằng thuộc tính của mình, khoá phải mượn PK của thực thể cha. Ví dụ: `lesson` thuộc `course`, định danh bằng (course_id, lesson_no). Với crow's foot, thực thể yếu thường không vẽ khác biệt.

## 5. Ví dụ: ER của LMS

```mermaid
erDiagram
    USER ||--o{ ENROLLMENT : "đăng ký"
    COURSE ||--o{ ENROLLMENT : "có"
    COURSE ||--o{ LESSON : "gồm"
    USER ||--o{ COURSE : "giảng dạy"

    USER {
        int user_id PK
        string email UK
        string full_name
        string role
    }
    COURSE {
        int course_id PK
        string title
        int instructor_id FK
        int capacity
    }
    LESSON {
        int lesson_id PK
        int course_id FK
        int lesson_no
        string title
    }
    ENROLLMENT {
        int user_id PK, FK
        int course_id PK, FK
        date enrolled_at
        string status
    }
```

Bản SQL chạy được của sơ đồ này nằm ở [practice/architecture/lms-schema.sql](../practice/architecture/lms-schema.sql).

## 6. Từ ER sang bảng

1. Mỗi entity thành một bảng, mỗi attribute thành một cột, chọn PK.
2. Quan hệ 1-N: đặt FK ở bảng phía "nhiều".
3. Quan hệ N-N: tạo bảng trung gian, PK kép gồm hai FK, thêm cột riêng của quan hệ (enrolled_at, status).
4. Quan hệ 1-1: FK có UNIQUE.
5. Kiểm tra normalization (1NF, 2NF, 3NF) để tránh dữ liệu lặp. Với báo cáo hoặc phân tích mới cân nhắc denormalization (xem database-design-mindmap).

## 7. Lỗi thường gặp

- Quên bảng trung gian cho quan hệ N-N, nhét danh sách id vào một cột.
- Đặt FK sai phía của quan hệ 1-N.
- Một thực thể chứa quá nhiều thứ không liên quan (thiếu tách bảng).
- Không ghi cardinality và tính bắt buộc trên quan hệ.
- Đặt tên không nhất quán (số ít, số nhiều lẫn lộn).

## 8. So với các sơ đồ khác

| Sơ đồ | Mô tả |
|---|---|
| ER | Cấu trúc dữ liệu ở mức khái niệm và logic |
| UML class diagram | Cấu trúc class trong code, có cả hành vi |
| Physical schema (SQL DDL) | Bảng thực tế, kiểu dữ liệu, index, ràng buộc |

## Công cụ

- Mermaid (`erDiagram`), dbdiagram.io, draw.io, MySQL Workbench, pgModeler.

## Câu hỏi tự kiểm tra

1. Vì sao quan hệ N-N cần bảng trung gian?
2. FK nằm ở phía nào trong quan hệ 1-N?
3. Thực thể yếu khác thực thể mạnh ở điểm nào?
4. Đọc ký hiệu `||--o{` bằng lời.
5. Thiết kế ER cho chức năng làm bài kiểm tra (Quiz, Question, Answer, Attempt).

## Nguồn tham khảo

- [Wikipedia: Entity-relationship model](https://en.wikipedia.org/wiki/Entity%E2%80%93relationship_model)
- [draw.io: Crow's foot notation](https://www.drawio.com/blog/crows-foot-notation)
- [OpenDSA: ERD notations](https://opendsa-server.cs.vt.edu/ODSA/Books/Database/html/ERDNotations.html)
- [Dartmouth CS61: ER modeling](https://cs.dartmouth.edu/~cs61/Lectures/04%20-%20ER%20Modeling/04%20-%20ER%20Modeling.html)
- [Mermaid: entity relationship diagram syntax](https://mermaid.js.org/syntax/entityRelationshipDiagram.html)
