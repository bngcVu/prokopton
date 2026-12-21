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
