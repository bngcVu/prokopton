# Contract: CLI

```text
verifix verify <semgrep.json> --repo <dir> [--index N] [--out <dir>]
```

- `<semgrep.json>`: output của `semgrep --json`; `--index` chọn phần tử trong `results` (mặc định 0).
- `--out`: thư mục ghi `verdict.json` và `trace.json` (mặc định `./verifix-out`).
- stdout: `Verdict` dạng JSON. stderr: thông báo lỗi.

| Exit code | Ý nghĩa |
| --- | --- |
| 0 | Có verdict (kể cả `uncertain`) |
| 2 | Đầu vào sai: file/dòng không tồn tại, không phải A05 |
| 3 | Cấu hình sai: thiếu thông tin đăng nhập model |

Biến môi trường: `VERIFIX_MODEL`, `VERIFIX_MAX_STEPS` (8), `VERIFIX_TOKEN_BUDGET` (60000),
`VERIFIX_MIN_CONFIDENCE` (0.6). Đăng nhập: `ant auth login` hoặc `ANTHROPIC_API_KEY`.

## `verifix scan`

```text
verifix scan <repo> [--findings <semgrep.json>] [--config <ruleset>] [--out <dir>]
```

- Không có `--findings`: chạy `semgrep --config <ruleset> --json` (mặc định `p/owasp-top-ten`) trên `<repo>`, ghi output vào `<out>/semgrep.json`. Cần cài `semgrep`.
- Có `--findings`: dùng output `semgrep --json` đã có, không chạy Semgrep.
- Chỉ finding A05 hợp lệ (CWE 89, 79, 78/77, 943, 94/95, đúng file và dòng) được điều tra; finding khác bị bỏ qua.
- `--out` nhận `report.json`, `report.md` và `traces/NNN-<file>-<dòng>.json` (mỗi finding một trace).
- stdout: tiến độ từng finding. Exit code như `verify`: 0 xong (kể cả `uncertain`), 2 đầu vào sai (không có repo, Semgrep lỗi hoặc không chạy được, file finding hỏng), 3 thiếu đăng nhập model.

