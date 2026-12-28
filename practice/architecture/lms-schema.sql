-- Schema LMS tương ứng ER diagram trong notes/er-diagram.md
-- Chạy thử với SQLite: sqlite3 lms.db < lms-schema.sql
-- Lưu ý: "user" là từ khoá dành riêng trong PostgreSQL, khi dùng PostgreSQL nên đổi tên bảng thành app_user.

PRAGMA foreign_keys = ON;

CREATE TABLE user (
    user_id   INTEGER PRIMARY KEY,
    email     TEXT NOT NULL UNIQUE,
    full_name TEXT NOT NULL,
    role      TEXT NOT NULL CHECK (role IN ('STUDENT', 'INSTRUCTOR', 'ADMIN'))
);

CREATE TABLE course (
    course_id     INTEGER PRIMARY KEY,
    title         TEXT NOT NULL,
    instructor_id INTEGER NOT NULL REFERENCES user(user_id),
    capacity      INTEGER NOT NULL CHECK (capacity > 0)
);

-- Thực thể yếu: định danh bằng (course_id, lesson_no)
CREATE TABLE lesson (
    lesson_id INTEGER PRIMARY KEY,
    course_id INTEGER NOT NULL REFERENCES course(course_id),
    lesson_no INTEGER NOT NULL,
    title     TEXT NOT NULL,
    UNIQUE (course_id, lesson_no)
);

-- Bảng trung gian cho quan hệ N-N giữa user và course
CREATE TABLE enrollment (
    user_id     INTEGER NOT NULL REFERENCES user(user_id),
    course_id   INTEGER NOT NULL REFERENCES course(course_id),
    enrolled_at TEXT NOT NULL DEFAULT (date('now')),
    status      TEXT NOT NULL DEFAULT 'ACTIVE' CHECK (status IN ('ACTIVE', 'CANCELLED', 'COMPLETED')),
    PRIMARY KEY (user_id, course_id)
);
