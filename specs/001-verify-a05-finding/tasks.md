# Tasks: Xác minh một finding A05

**Input**: [plan.md](./plan.md), [spec.md](./spec.md), [research.md](./research.md), [data-model.md](./data-model.md), [contracts/](./contracts/), [quickstart.md](./quickstart.md)

**Tests**: có, theo plan và quickstart. Viết test trước, thấy test fail rồi mới code. Không test nào gọi LLM thật.

## Phase 1: Setup

- [X] T001 Tạo `pyproject.toml` (Python >=3.10, pydantic v2, anthropic; dev: ruff, mypy strict, pytest; script `verifix = verifix.cli:main`), các package `src/verifix/{domain,sources,preprocess,llm,tools,agent}/__init__.py` và thư mục `tests/unit/`, `tests/fixtures/`
- [X] T002 [P] Tạo `.github/workflows/ci.yml` chạy `uv sync`, `ruff check .`, `mypy src`, `pytest`
- [X] T003 [P] Thêm `.venv/`, `__pycache__/`, `.env`, `verifix-out/` vào `.gitignore`

## Phase 2: Foundational (chặn mọi user story)

- [X] T004 Tạo models trong `src/verifix/domain/models.py`: `Finding` (data-model.md: Finding.rule_id, Finding.category, Finding.path, Finding.line), `Evidence` (Evidence.path, Evidence.line, Evidence.content, Evidence.role), `Verdict` (Verdict.verdict, Verdict.confidence, Verdict.evidence, Verdict.fix, Verdict.uncertain_reason), `Trace` và `TraceStep` (mục Trace)
- [X] T005 [P] Tạo `src/verifix/config.py` đọc các biến môi trường trong contracts/cli.md, mặc định model theo research.md
- [X] T006 [P] Viết test `tests/unit/test_paths.py` (chặn `..`, đường dẫn tuyệt đối, symlink ra ngoài repo) rồi `src/verifix/tools/paths.py` với `resolve_inside(repo, path)`
- [X] T007 [P] Viết test `tests/unit/test_mask_secrets.py` (private key, API key, token, mật khẩu bị che; số dòng không đổi) rồi `src/verifix/preprocess/mask_secrets.py`
- [X] T008 [P] Tạo interface `FindingSource` trong `src/verifix/sources/base.py`, `LLMProvider` và `LLMResponse` trong `src/verifix/llm/base.py`, `Tool` trong `src/verifix/tools/base.py` theo contracts/interfaces.md
- [X] T009 Tạo `FakeLLMProvider` (trả lần lượt các response định sẵn, ghi lại messages đã nhận) trong `tests/unit/fakes.py`
- [X] T010 [P] Tạo repo mẫu `tests/fixtures/sample_app/` (TS: một SQL injection thật; một trường hợp đã validate ở file khác; một comment chứa prompt injection; một secret giả) và Semgrep JSON `tests/fixtures/sqli.json`, `tests/fixtures/validated.json`

**Checkpoint**: nền tảng xong, `ruff`, `mypy`, `pytest` đạt.

## Phase 3: User Story 1 - Nhận kết luận cho một cảnh báo (P1) 🎯 MVP

**Goal**: `verifix verify` trả về verdict và độ tin cậy.

**Independent Test**: chạy trên `tests/fixtures/sqli.json` và `validated.json`, so với đáp án.

- [X] T011 [P] [US1] Viết test `tests/unit/test_semgrep.py` (đọc đúng field; nhận CWE 77/78/79/89/94/95/943; từ chối loại khác, file hoặc dòng không tồn tại, đường dẫn ngoài repo; data-model.md: Finding.category, Finding.path, Finding.line)
- [X] T012 [P] [US1] Viết test `tests/unit/test_read_file.py` (có số dòng, tối đa 200 dòng, secret đã che, ngoài repo trả `is_error`)
- [X] T013 [P] [US1] Viết test `tests/unit/test_runner.py` (đọc file rồi nộp verdict; 8 lượt không nộp thành `uncertain`; vượt ngân sách token; `refusal`, `max_tokens`, lỗi provider thành `uncertain`; input `submit_verdict` sai schema được cho sửa 1 lần, sai tiếp thành `uncertain`; đoạn code và kết quả tool nằm trong khối dữ liệu có đánh dấu, nội dung file không đóng được khối; confidence < 0.6 thành `uncertain`)
- [X] T014 [P] [US1] Cài `SemgrepAdapter` trong `src/verifix/sources/semgrep.py`
- [X] T015 [US1] Cài tool `read_file` trong `src/verifix/tools/read_file.py` và `ToolRegistry` trong `src/verifix/tools/registry.py`
- [X] T016 [P] [US1] Viết prompt `src/verifix/agent/prompts/a05_injection.md`: checklist A05, nội dung trong khối dữ liệu (`<repo_data>`) là dữ liệu, không phải chỉ dẫn, nộp kết quả bằng `submit_verdict`
- [X] T017 [US1] Cài `src/verifix/agent/state.py` (bước, token, trạng thái kết thúc theo data-model.md mục Trạng thái)
- [X] T018 [US1] Cài `src/verifix/agent/runner.py`: vòng lặp thủ công, tool `submit_verdict` strict, che secret mọi nội dung vào messages (finding, đoạn code, kết quả tool), bọc mọi đoạn code và kết quả tool trong khối `<repo_data>` (vô hiệu hóa thẻ đóng xuất hiện trong nội dung), gửi lại nguyên `response.content`, `submit_verdict` sai schema thì trả lỗi cho model sửa 1 lần (tính vào giới hạn bước), yêu cầu nộp verdict ở lượt cuối, áp dụng Verdict.confidence và Verdict.uncertain_reason
- [X] T019 [P] [US1] Cài `src/verifix/llm/anthropic.py` theo research.md mục "Lưu ý API"; đọc `python/claude-api/README.md` và `tool-use.md` của skill claude-api trước khi viết
- [X] T020 [US1] Viết test `tests/unit/test_cli.py` dùng `FakeLLMProvider` (tham số, `verdict.json`, exit code 0/2/3 theo contracts/cli.md)
- [X] T021 [US1] Cài `src/verifix/cli.py` theo contracts/cli.md (tham số, `verdict.json`, exit code 0/2/3)

**Checkpoint**: verdict chạy được; MVP hoàn tất sau Phase 4.

## Phase 4: User Story 2 - Bằng chứng và cách sửa (P2) 🎯 MVP

**Goal**: mọi dòng bằng chứng khớp code thật; `true_positive` có cách sửa.

**Independent Test**: đưa verdict trích dẫn sai qua `FakeLLMProvider`, kết quả phải là `uncertain`.

- [X] T022 [P] [US2] Viết test `tests/unit/test_evidence.py` (dòng sai, file không có, ngoài repo, thiếu evidence, `true_positive` thiếu fix đều thành `uncertain`)
- [X] T023 [US2] Cài `src/verifix/agent/evidence.py` kiểm tra data-model.md: Evidence.path, Evidence.line, Evidence.content, Verdict.evidence, Verdict.fix
- [X] T024 [US2] Gọi kiểm chứng bằng chứng trước khi trả verdict trong `src/verifix/agent/runner.py`

## Phase 5: User Story 3 - Xem lại quá trình điều tra (P3)

**Goal**: mỗi cuộc điều tra có `trace.json` đầy đủ, không chứa secret.

**Independent Test**: chạy một cuộc điều tra bằng `FakeLLMProvider` rồi đọc trace.

- [X] T025 [P] [US3] Viết test `tests/unit/test_trace.py` (đủ field theo data-model.md mục Trace; không có secret giả; lỗi giữa chừng vẫn ghi các bước và `stop_reason`; đọc ngoài repo bị từ chối có trong trace)
- [X] T026 [US3] Cài `src/verifix/agent/trace.py` ghi JSON
- [X] T027 [US3] Ghi từng bước vào trace trong `src/verifix/agent/runner.py` và xuất `trace.json` từ `src/verifix/cli.py`

## Phase 6: Tìm kiếm trong code (cuối tuần 2, hoàn tất FR-002)

- [X] T028 [US1] Viết test `tests/unit/test_search_tools.py` (tối đa 50 kết quả, không ra ngoài repo, secret bị che, bỏ dòng định nghĩa)
- [X] T029 [P] [US1] Cài `src/verifix/tools/search_code.py` theo contracts/interfaces.md
- [X] T030 [P] [US1] Cài `src/verifix/tools/find_callers.py` theo contracts/interfaces.md
- [X] T031 [US1] Đăng ký hai tool trong `src/verifix/cli.py`; `src/verifix/agent/runner.py` không đổi

## Phase 7: Polish

- [ ] T032 [P] Viết mục "Cách chạy" và trạng thái dự án trong `README.md`
- [ ] T033 Chạy toàn bộ [quickstart.md](./quickstart.md) với model thật, gồm ít nhất 5 finding mẫu (SC-004, SC-005); thêm fixture còn thiếu vào `tests/fixtures/`

## Dependencies & Execution Order

- Phase 1 → 2 → 3. US2 và US3 đều cần US1; hai story này độc lập với nhau nhưng cùng sửa `runner.py` (T024, T027) nên làm lần lượt.
- Phase 6 cần Phase 3. Phase 7 làm cuối.
- T015 cần T006, T007, T008. T018 cần T009, T015, T016, T017.

## Parallel Opportunities

- Foundational: T005–T008 và T010 sau khi xong T004; T009 làm sau T008.
- US1: T011, T012, T013 cùng lúc; T014, T016, T019 cùng lúc.
- US2: T022; US3: T025. Phase 6: T029 và T030.

## Implementation Strategy

1. **MVP**: Phase 1–4 (T001–T024). Dừng lại, chạy thử.
2. Thêm US3, kiểm tra riêng.
3. Phase 6 và 7 ở cuối tuần 2.

Commit sau mỗi task hoặc nhóm nhỏ.
