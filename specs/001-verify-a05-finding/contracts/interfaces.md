# Contract: interface nội bộ (base.py)

| Interface | Thành viên | Ghi chú |
| --- | --- | --- |
| `FindingSource` | `load(path, index) -> Finding` | `SemgrepAdapter` |
| `LLMProvider` | `complete(system, messages, tools) -> LLMResponse` | `LLMResponse`: content gốc, tool_calls, stop_reason, usage |
| `Tool` | `name`, `schema`, `run(input) -> str` | chỉ đọc; lỗi trả về dạng kết quả có `is_error` |

## Tool
- `read_file(path, start_line=1, end_line=None)`: trả nội dung có số dòng, tối đa 200 dòng mỗi lần.
- `search_code(pattern, glob=None)` (phase 2): tối đa 50 kết quả `path:line: nội dung`.
- `find_callers(function_name)` (phase 2): như trên, bỏ dòng định nghĩa.
- `submit_verdict(...)`: các field của `Verdict`. `uncertain_reason`: model điền khi tự chọn `uncertain`; hệ thống điền khi hạ cấp verdict. Input sai schema: trả lỗi cho model sửa 1 lần.

## Khối dữ liệu
Mọi đoạn code và kết quả tool đưa vào messages được bọc trong `<repo_data path="...">...</repo_data>`; chuỗi thẻ đóng xuất hiện trong nội dung bị vô hiệu hóa.
