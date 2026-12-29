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

## 9. Ba mức mô hình dữ liệu

| Mức | Mô tả | Chi tiết |
|---|---|---|
| Conceptual (khái niệm) | Thực thể chính và quan hệ, độc lập công nghệ | Trao đổi với người nghiệp vụ, thường chưa có khoá ngoại hay kiểu dữ liệu |
| Logical (logic) | Thêm thuộc tính, khoá, chuẩn hoá, độc lập với DBMS cụ thể | Nơi vẽ ER hoàn chỉnh như mục 5 |
| Physical (vật lý) | Bảng, kiểu dữ liệu, index, ràng buộc của một DBMS cụ thể | File SQL DDL như [lms-schema.sql](../practice/architecture/lms-schema.sql) |

Theo Wikipedia: mô hình logic phát triển độc lập với DBMS sẽ triển khai nó, còn mô hình vật lý phụ thuộc công nghệ vì mỗi DBMS khác nhau một chút.

## 10. Các loại khoá

| Loại | Ý nghĩa | Ví dụ |
|---|---|---|
| Super key | Tập cột xác định duy nhất một dòng (có thể thừa cột) | (user_id, email) |
| Candidate key | Super key tối thiểu | user_id, email |
| Primary key | Candidate key được chọn làm khoá chính | user_id |
| Alternate key | Candidate key còn lại, thường đặt UNIQUE | email |
| Composite key | Khoá gồm nhiều cột | (user_id, course_id) trong enrollment |
| Foreign key | Cột tham chiếu PK của bảng khác | enrollment.course_id |

Natural key và surrogate key:

| | Natural key | Surrogate key |
|---|---|---|
| Là gì | Định danh có ý nghĩa ngoài đời (email, mã sinh viên, CMND) | Số hoặc UUID do hệ thống sinh, không mang ý nghĩa |
| Ưu | Dễ hiểu, không cần cột thêm | Ngắn, ổn định, không đổi khi nghiệp vụ đổi |
| Nhược | Có thể đổi, có thể dài | Cần UNIQUE trên natural key để tránh trùng nghiệp vụ |

Theo tài liệu tham khảo: nên dùng surrogate key khi không có natural key, hoặc khi khoá ứng viên quá dài hoặc mang ý nghĩa nhúng trong đó. Cách làm phổ biến: PK là surrogate (`user_id`) và email vẫn UNIQUE.

## 11. Quan hệ đặc biệt

### 11.1. Quan hệ đệ quy (recursive, self-reference)
Một thực thể liên kết với chính nó. Ví dụ: khoá học có khoá tiên quyết (N-N giữa Course và Course, cần bảng trung gian `course_prerequisite(course_id, prerequisite_id)`); bình luận có bình luận cha (1-N, `comment.parent_id` trỏ về `comment`).

```mermaid
erDiagram
    COURSE ||--o{ COURSE_PREREQUISITE : "cần"
    COURSE ||--o{ COURSE_PREREQUISITE : "là tiên quyết của"
    COURSE_PREREQUISITE {
        int course_id PK, FK
        int prerequisite_id PK, FK
    }
```

### 11.2. Quan hệ ba ngôi (ternary)
Ba thực thể cùng tham gia một quan hệ. Ví dụ: Giảng viên dạy Môn học cho Lớp trong một Học kỳ. Hiện thực bằng một bảng trung gian chứa FK của cả ba. Chỉ dùng khi quan hệ không tách được thành các quan hệ hai ngôi mà không mất thông tin.

### 11.3. Identifying và non-identifying
- Identifying: PK của bảng cha là một phần PK của bảng con (lesson có khoá (course_id, lesson_no)). Đường nối thường vẽ nét liền.
- Non-identifying: bảng con chỉ có FK thường, không nằm trong PK (course có instructor_id). Thường vẽ nét đứt.

### 11.4. Tuỳ chọn và bắt buộc (participation)
Ký hiệu crow's foot thể hiện luôn: `o` là không bắt buộc (0), `|` là bắt buộc (1). Ví dụ `COURSE ||--o{ LESSON`: một course có không hoặc nhiều lesson; mỗi lesson thuộc đúng một course.

## 12. Supertype và subtype (kế thừa)

Khi nhiều thực thể có chung thuộc tính nhưng cũng có thuộc tính riêng, tách thành supertype chứa phần chung và subtype chứa phần riêng. Subtype thừa hưởng PK từ supertype.

Ví dụ: USER (chung) và STUDENT, INSTRUCTOR (riêng).

```mermaid
erDiagram
    USER ||--o| STUDENT : "là"
    USER ||--o| INSTRUCTOR : "là"
    USER {
        int user_id PK
        string email
        string role
    }
    STUDENT {
        int user_id PK, FK
        string student_code
    }
    INSTRUCTOR {
        int user_id PK, FK
        string bio
    }
```

Hai ràng buộc cần xác định:
- Disjoint (rời nhau) hay overlapping (chồng nhau): một user chỉ là một loại, hay vừa là học viên vừa là giảng viên?
- Complete (đầy đủ) hay partial (một phần): mọi user có thuộc subtype nào không?

Thuộc tính phân biệt (discriminator) như `role` cho biết dòng thuộc subtype nào.

Ba cách hiện thực (kiến thức chung):

| Cách | Mô tả | Ưu | Nhược |
|---|---|---|---|
| Một bảng chung (single table) | Gộp tất cả cột, thêm cột discriminator | Truy vấn đơn giản | Nhiều cột NULL |
| Bảng cha và bảng con (class table) | Như hình trên | Chuẩn hoá tốt | Cần JOIN |
| Mỗi subtype một bảng đủ cột (concrete table) | Lặp cột chung ở từng bảng | Không JOIN | Lặp dữ liệu, khó truy vấn chung |

## 13. Chuẩn hoá qua ví dụ

Bảng chưa chuẩn hoá `enrollment_raw(user_id, user_name, course_ids, course_titles)`:

| Dạng chuẩn | Quy tắc | Sửa |
|---|---|---|
| 1NF | Mỗi ô một giá trị nguyên tử, không lặp nhóm | Tách `course_ids` thành nhiều dòng (user_id, course_id) |
| 2NF | Đã 1NF và cột không khoá phụ thuộc toàn bộ khoá chính, không chỉ một phần | Với khoá (user_id, course_id), `user_name` chỉ phụ thuộc user_id nên tách sang bảng user; `title` tách sang bảng course |
| 3NF | Đã 2NF và không có phụ thuộc bắc cầu | Nếu course lưu `instructor_name` suy ra từ `instructor_id` thì bỏ cột này, JOIN sang user |

Kết quả khớp với schema user, course, enrollment. Denormalization (cố ý lặp dữ liệu để đọc nhanh, báo cáo) chỉ cân nhắc sau khi đã chuẩn hoá, xem [database-design-mindmap.md](database-design-mindmap.md).

## 14. Ràng buộc và hành vi khi xoá

Các ràng buộc trong schema LMS: PRIMARY KEY, FOREIGN KEY, NOT NULL, UNIQUE, CHECK (capacity > 0, role chỉ nhận giá trị cho phép), DEFAULT.

Khi xoá hoặc sửa dòng cha mà còn dòng con, FK có thể cấu hình:

| Tuỳ chọn | Kết quả | Dùng khi |
|---|---|---|
| RESTRICT / NO ACTION | Không cho xoá | Mặc định an toàn, vd xoá course còn học viên |
| CASCADE | Xoá luôn dòng con | Dữ liệu con vô nghĩa khi mất cha, vd lesson theo course |
| SET NULL | Đặt FK thành NULL | Quan hệ tuỳ chọn |

Tuỳ chọn khác: soft delete (cột `deleted_at` thay vì xoá thật) khi cần giữ lịch sử.

## 15. Index

- PK và UNIQUE thường tự có index.
- Nên đánh index cho cột FK và cột hay dùng trong WHERE, JOIN, ORDER BY (vd `enrollment.course_id`, vì PK kép (user_id, course_id) chỉ giúp tra theo user_id trước).
- Đánh quá nhiều index làm ghi chậm và tốn bộ nhớ.
- Kiểm tra bằng `EXPLAIN` khi truy vấn chậm.

## 16. Quy ước đặt tên và cột kiểm toán

- Thống nhất cả schema: snake_case, số ít hoặc số nhiều (chọn một), PK dạng `<bảng>_id`, FK trùng tên PK bảng cha.
- Tránh tên là từ khoá dành riêng (`user`, `order`, `group`); bảng `user` trong PostgreSQL phải đổi, vd `app_user`.
- Cột kiểm toán hay dùng: `created_at`, `updated_at`, `created_by`, `deleted_at`.

## 17. Truy vấn trên schema LMS

Các câu dưới đây đã chạy thử trên [lms-schema.sql](../practice/architecture/lms-schema.sql) với vài dòng dữ liệu mẫu.

Danh sách học viên đang học từng khoá:

```sql
SELECT c.title, u.full_name
FROM enrollment e
JOIN user u   ON u.user_id = e.user_id
JOIN course c ON c.course_id = e.course_id
WHERE e.status = 'ACTIVE'
ORDER BY c.title;
```

Số học viên và chỗ còn trống của mỗi khoá (LEFT JOIN để khoá chưa có ai vẫn hiện):

```sql
SELECT c.title,
       COUNT(e.user_id)               AS so_hoc_vien,
       c.capacity - COUNT(e.user_id)  AS con_cho
FROM course c
LEFT JOIN enrollment e
       ON e.course_id = c.course_id AND e.status = 'ACTIVE'
GROUP BY c.course_id;
```

Học viên chưa đăng ký khoá có course_id = 2:

```sql
SELECT u.full_name
FROM user u
WHERE u.role = 'STUDENT'
  AND NOT EXISTS (SELECT 1 FROM enrollment e
                  WHERE e.user_id = u.user_id AND e.course_id = 2);
```

## 18. Anti-pattern thường gặp (kiến thức chung)

| Anti-pattern | Vấn đề | Cách sửa |
|---|---|---|
| Danh sách trong một cột ("1,5,9") | Vi phạm 1NF, không có FK, khó truy vấn | Bảng trung gian |
| EAV (bảng entity, attribute, value) | Mất kiểu dữ liệu, truy vấn phức tạp | Cột thật, hoặc JSON có kiểm soát |
| Polymorphic association (một cột `target_id` trỏ nhiều bảng theo `target_type`) | Không có FK thật | Mỗi quan hệ một bảng trung gian, hoặc supertype |
| Bảng "thần thánh" quá nhiều cột | Khó hiểu, nhiều NULL | Tách thực thể |
| Không đặt UNIQUE cho natural key | Trùng dữ liệu nghiệp vụ | Thêm UNIQUE |
| Dùng FLOAT cho tiền | Sai số làm tròn | DECIMAL hoặc lưu số nguyên đơn vị nhỏ nhất |

## 19. ER và NoSQL (kiến thức chung)

ER dành cho dữ liệu quan hệ. Với document store (MongoDB) vẫn nên vẽ ER để hiểu quan hệ, nhưng khi lưu có thể nhúng (embed) dữ liệu con vào tài liệu cha thay vì tách bảng, đánh đổi lặp dữ liệu lấy tốc độ đọc.

## Câu hỏi tự kiểm tra

1. Vì sao quan hệ N-N cần bảng trung gian?
2. FK nằm ở phía nào trong quan hệ 1-N?
3. Thực thể yếu khác thực thể mạnh ở điểm nào?
4. Đọc ký hiệu `||--o{` bằng lời.
5. Thiết kế ER cho chức năng làm bài kiểm tra (Quiz, Question, Answer, Attempt).
6. Khác nhau giữa candidate key, primary key và alternate key?
7. Khi nào dùng surrogate key, khi nào dùng natural key?
8. Vẽ ER có quan hệ đệ quy (bình luận có bình luận cha) và nêu cách hiện thực.
9. Chuẩn hoá bảng `enrollment_raw` ở mục 13 đến 3NF.

## Nguồn tham khảo

- [Wikipedia: Entity-relationship model](https://en.wikipedia.org/wiki/Entity%E2%80%93relationship_model)
- [draw.io: Crow's foot notation](https://www.drawio.com/blog/crows-foot-notation)
- [OpenDSA: ERD notations](https://opendsa-server.cs.vt.edu/ODSA/Books/Database/html/ERDNotations.html)
- [Dartmouth CS61: ER modeling](https://cs.dartmouth.edu/~cs61/Lectures/04%20-%20ER%20Modeling/04%20-%20ER%20Modeling.html)
- [Mermaid: entity relationship diagram syntax](https://mermaid.js.org/syntax/entityRelationshipDiagram.html)
- [Wikipedia: Entity-relationship model (conceptual, logical, physical)](https://www.wikipedia.org/wiki/ER_model)
- [Advanced Data Modeling: supertype, subtype, discriminator](https://thartmanoftheredwoods.github.io/CIS-50/Chapter_5.html)
- [CPSC 304: ER and database design](https://www.cs.ubc.ca/~laks/cpsc304/Unit02-DBDesign.pdf)
