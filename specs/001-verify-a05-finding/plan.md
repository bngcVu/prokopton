# Implementation Plan: Xác minh một finding A05

**Branch**: `001-verify-a05-finding` | **Date**: 2026-12-21 | **Spec**: [spec.md](./spec.md)

## Summary

CLI nhận một finding A05 từ file JSON của Semgrep, chạy vòng lặp ReAct với tool chỉ đọc, trả về
`Verdict` có bằng chứng đã được kiểm chứng và ghi trace. Quyết định kỹ thuật: [research.md](./research.md).

## Technical Context

**Language/Version**: Python >= 3.10 (máy hiện có 3.10.11), quản lý bằng `uv`

**Primary Dependencies**: `pydantic` v2, `anthropic` (SDK chính thức); CLI dùng `argparse`

**Storage**: file JSON (finding đầu vào, verdict, trace)

**Testing**: `pytest` với `FakeLLMProvider`; `ruff`, `mypy --strict`

**Target Platform**: Windows và Linux (CI GitHub Actions)

**Project Type**: CLI

**Performance Goals**: 90% cuộc điều tra dưới 2 phút (SC-004)

**Constraints**: tối đa 8 bước (1 bước = 1 lượt gọi model) và 60.000 token mỗi finding; ngưỡng tin cậy 0.6

**Scale/Scope**: một finding mỗi lần chạy; repo cỡ Juice Shop

## Constitution Check

| Nguyên tắc | Cách đáp ứng | Kết quả |
| --- | --- | --- |
| I. Tool chỉ đọc | Interface `Tool` chỉ có thao tác đọc; không có subprocess | Đạt |
| II. Trong repo | Một hàm `resolve_inside(repo, path)` dùng chung cho mọi tool | Đạt |
| III. Che secret | Che tại một điểm duy nhất trước khi nội dung vào messages và trace; `mask_secrets` là hàm tiện ích thuần, không phải implementation thay thế được, nên gọi trực tiếp | Đạt |
| IV. Chỉ phụ thuộc base.py | `AgentRunner` nhận `LLMProvider`, `ToolRegistry`; CLI khởi tạo | Đạt |
| V. Test không gọi LLM | `FakeLLMProvider` | Đạt |
| VI. ruff, mypy, pytest | CI ở phase 1 | Đạt |
| VII. Không pattern thừa | Hoãn factory, chain, builder, repository, decorators | Đạt |

Code của repo được bọc trong khối `<repo_data>` trong prompt (ràng buộc của constitution).

Đánh giá lại sau thiết kế: vẫn đạt, không có vi phạm.

## Project Structure

```text
specs/001-verify-a05-finding/
├── plan.md, research.md, data-model.md, quickstart.md
└── contracts/cli.md, contracts/interfaces.md

src/verifix/
├── cli.py, config.py
├── domain/models.py
├── sources/{base.py, semgrep.py}
├── preprocess/mask_secrets.py
├── llm/{base.py, anthropic.py}
├── tools/{base.py, registry.py, paths.py, read_file.py}
└── agent/{runner.py, state.py, trace.py, evidence.py, prompts/a05_injection.md}

tests/{fixtures/, unit/}
.github/workflows/ci.yml
pyproject.toml
```

**Structure Decision**: theo cây thư mục trong README, chỉ tạo phần tính năng này cần.

Khác README:
- Lệnh là `verifix verify` (một finding); `verifix scan` thuộc spec sau.
- Thêm `tools/paths.py` và `agent/evidence.py`.
- Chưa tạo `report/`, `storage/`, `preprocess/chain.py`, `sources/factory.py`, `llm/decorators.py`,
  `agent/reflect.py`.

## Phases

1. **Lõi với `read_file`** (cuối tuần 1): khung dự án, CI, models, đọc finding, che secret,
   `read_file`, provider, agent loop, kiểm chứng bằng chứng, trace, CLI.
2. **`search_code` và `find_callers`** (cuối tuần 2): thêm `tools/search_code.py`,
   `tools/find_callers.py`, không sửa runner.
3. **Sau tính năng này**: Ollama provider, quét cả repo, báo cáo, eval, tự phản biện.

FR-002 chỉ đạt đủ sau phase 2.

## Complexity Tracking

Không có vi phạm cần giải trình.
