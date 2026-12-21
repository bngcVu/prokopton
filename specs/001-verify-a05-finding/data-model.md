# Data Model

## Finding
| Field | Kiểu | Ràng buộc |
| --- | --- | --- |
| rule_id | str | bắt buộc |
| category | `sql_injection` \| `nosql_injection` \| `xss` \| `command_injection` \| `code_injection` | suy từ CWE |
| message | str | |
| path | str | tương đối, nằm trong repo, file tồn tại |
| line | int | 1 <= line <= số dòng của file |

## Evidence
| Field | Kiểu | Ràng buộc |
| --- | --- | --- |
| path | str | nằm trong repo |
| line | int | >= 1 |
| content | str | khớp dòng thật (bỏ khoảng trắng đầu cuối và dấu `,` `;` cuối dòng, so sau khi che secret) |
| role | str | vai trò trong lập luận |

## Verdict
| Field | Kiểu | Ràng buộc |
| --- | --- | --- |
| verdict | `true_positive` \| `false_positive` \| `uncertain` | |
| confidence | float | 0 đến 1 |
| reasoning | str | |
| evidence | list[Evidence] | >= 1 nếu khác `uncertain` |
| fix | str \| None | bắt buộc nếu `true_positive` |
| uncertain_reason | str \| None | bắt buộc nếu `uncertain` |

Hạ xuống `uncertain` khi: bằng chứng không khớp, confidence < 0.6, hết bước hoặc token, lỗi model.

## Trace
`finding`, `model`, `started_at`, `steps[]`, `verdict`, `total_tokens`, `duration_seconds`,
`stop_reason`. Mỗi step: `index`, `text`, `tool_name`, `tool_input`, `tool_output`, `is_error`,
`input_tokens`, `output_tokens`, `duration_seconds`. Mọi nội dung đã che secret.

Mỗi lời gọi tool là một step; `index` là số thứ tự lượt gọi model, nên một lượt gọi nhiều tool
cho nhiều step cùng `index`, token chỉ ghi ở step đầu. `stop_reason` là trạng thái ở mục dưới.

## Trạng thái cuộc điều tra
`running` → `concluded` | `step_limit` | `token_limit` | `error`
