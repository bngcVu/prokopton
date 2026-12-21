# Feature Specification: Xác minh một finding A05

**Feature Branch**: `001-verify-a05-finding`

**Created**: 2026-12-21

**Status**: Draft

**Input**: User description: "Dựa trên README.md, chỉ phần lõi MVP: nhận một finding A05 từ Semgrep, agent tự điều tra code, trả về verdict (true_positive, false_positive hoặc uncertain), độ tin cậy, dòng code làm bằng chứng, cách sửa và file trace."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Nhận kết luận cho một cảnh báo (Priority: P1)

Lập trình viên đưa vào một cảnh báo injection (A05) và mã nguồn chứa nó. Agent tự xem thêm code
liên quan rồi trả về kết luận: lỗi thật, báo sai, hay chưa chắc chắn, kèm độ tin cậy.

**Why this priority**: đây là giá trị cốt lõi, giúp người dùng không phải tự lọc cảnh báo.

**Independent Test**: đưa vào một cảnh báo đã biết đáp án và kiểm tra kết luận trả về.

**Acceptance Scenarios**:

1. **Given** input người dùng đi thẳng vào câu truy vấn, **When** agent điều tra, **Then** kết luận là `true_positive`.
2. **Given** input đã được validate ở một hàm trong file khác, **When** agent điều tra, **Then** agent tìm đến file đó và kết luận `false_positive`.
3. **Given** không đủ bằng chứng khi hết giới hạn điều tra, **When** agent dừng, **Then** kết luận là `uncertain`.

---

### User Story 2 - Kiểm chứng bằng chứng và biết cách sửa (Priority: P2)

Người dùng xem các dòng code agent dựa vào để kết luận, và nhận gợi ý sửa khi đó là lỗi thật.

**Why this priority**: kết luận không có bằng chứng thì người dùng không tin được.

**Independent Test**: mở từng vị trí được trích dẫn và đối chiếu với nội dung file.

**Acceptance Scenarios**:

1. **Given** một kết luận `true_positive` hoặc `false_positive`, **When** người dùng xem kết quả, **Then** có ít nhất một dòng bằng chứng (file, số dòng, nội dung) khớp với code thật.
2. **Given** một kết luận `true_positive`, **When** người dùng xem kết quả, **Then** có mô tả cách sửa.
3. **Given** agent trích dẫn một dòng không tồn tại, **When** hệ thống kiểm tra, **Then** kết luận bị hạ xuống `uncertain`.

---

### User Story 3 - Xem lại quá trình điều tra (Priority: P3)

Người dùng mở file trace để biết agent đã xem gì, theo thứ tự nào và tốn bao nhiêu.

**Why this priority**: dùng để debug kết luận sai và lấy số liệu chi phí.

**Independent Test**: chạy một cuộc điều tra rồi đọc file trace.

**Acceptance Scenarios**:

1. **Given** một cuộc điều tra đã kết thúc, **When** người dùng mở trace, **Then** thấy từng bước, công cụ đã dùng, kết quả, chi phí và thời gian.
2. **Given** cuộc điều tra bị lỗi giữa chừng, **When** người dùng mở trace, **Then** thấy các bước đã làm và nguyên nhân dừng.

### Edge Cases

- File hoặc dòng trong cảnh báo không tồn tại trong repo: báo lỗi rõ, không điều tra.
- Agent yêu cầu đọc đường dẫn ngoài repo: bị từ chối, việc từ chối được ghi vào trace.
- Code chứa comment ra lệnh cho agent: được coi là dữ liệu, không làm theo.
- Đoạn code có secret: được che trước khi gửi cho model và không xuất hiện trong trace.
- Dịch vụ model lỗi hoặc trả về câu trả lời sai định dạng: thử lại có giới hạn, sau đó trả `uncertain` kèm lý do.
- Cảnh báo không thuộc A05: bị từ chối với thông báo rõ.
- File quá lớn: agent chỉ đọc theo từng đoạn.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Hệ thống MUST nhận một cảnh báo A05 (SQL injection, XSS, command injection) gồm loại lỗi, mô tả, file và dòng, cùng đường dẫn repo.
- **FR-002**: Agent MUST tự quyết định cần xem thêm gì, ít nhất có khả năng đọc file, tìm kiếm trong code và tìm nơi gọi một hàm.
- **FR-003**: Mọi khả năng của agent MUST chỉ đọc và chỉ trong phạm vi repo đang quét.
- **FR-004**: Hệ thống MUST che secret trước khi gửi nội dung cho model.
- **FR-005**: Hệ thống MUST giới hạn mỗi cuộc điều tra ở tối đa 8 bước và một ngân sách token cấu hình được.
- **FR-006**: Kết quả MUST gồm verdict (`true_positive`, `false_positive`, `uncertain`), độ tin cậy từ 0 đến 1, lý giải ngắn, bằng chứng và cách sửa (bắt buộc khi `true_positive`).
- **FR-007**: Hệ thống MUST kiểm tra từng dòng bằng chứng tồn tại đúng trong file trước khi trả kết quả.
- **FR-008**: Khi thiếu bằng chứng, độ tin cậy dưới ngưỡng, hết giới hạn hoặc lỗi, kết quả MUST là `uncertain` kèm lý do.
- **FR-009**: Hệ thống MUST ghi một file trace cho mỗi cuộc điều tra, gồm từng bước, công cụ, kết quả, token và thời gian.
- **FR-010**: Người dùng MUST đổi được model sử dụng bằng cấu hình.

### Key Entities

- **Finding**: cảnh báo đầu vào: mã rule, loại lỗi, mô tả, file, dòng.
- **Evidence**: một vị trí trong code: file, dòng, nội dung, vai trò trong lập luận.
- **Verdict**: kết luận, độ tin cậy, lý giải, danh sách Evidence, cách sửa.
- **Trace**: bản ghi các bước của một cuộc điều tra, gắn với một Finding và một Verdict.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% cuộc điều tra kết thúc bằng một verdict hợp lệ hoặc thông báo lỗi đầu vào, không bị treo.
- **SC-002**: 100% dòng bằng chứng trong kết quả khớp với nội dung file.
- **SC-003**: 100% cuộc điều tra có trace đủ để dựng lại thứ tự các bước.
- **SC-004**: 90% cuộc điều tra hoàn tất trong dưới 2 phút.
- **SC-005**: Trên bộ cảnh báo thử có đáp án (ít nhất 5 cảnh báo, gồm cả lỗi thật và báo sai), đúng ít nhất 4/5.
- **SC-006**: 0 lần đọc ngoài repo và 0 secret gửi đi trong các kịch bản kiểm thử.

## Assumptions

- Cảnh báo đã có sẵn từ Semgrep; việc chạy quét, bỏ trùng và lọc file test thuộc tính năng sau.
- Mã nguồn được phân tích là JavaScript/TypeScript.
- Ngoài phạm vi: xử lý hàng loạt, báo cáo tổng hợp, bộ eval 20–30 finding và so sánh cấu hình, bước tự phản biện, comment lên pull request, tự sửa code.
- Ngưỡng độ tin cậy mặc định là 0.6, cấu hình được.
- Cần truy cập được một model (dịch vụ API hoặc chạy local).
