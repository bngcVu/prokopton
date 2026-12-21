# Quickstart: kiểm chứng tính năng

## Chuẩn bị
```powershell
uv sync
ant auth login   # hoặc đặt ANTHROPIC_API_KEY
```

## Kiểm tra không cần model
```powershell
uv run ruff check .
uv run mypy src
uv run pytest
```
Kỳ vọng: tất cả đạt. Test phải phủ: đường dẫn ngoài repo bị từ chối, secret bị che, trích dẫn sai
thành `uncertain`, hết 8 bước thành `uncertain`, finding không phải A05 bị từ chối.

## Chạy thật
```powershell
uv run verifix verify tests/fixtures/sqli.json --repo tests/fixtures/sample_app
```
Kỳ vọng: stdout có `true_positive`, ít nhất một evidence và `fix`; `verifix-out/trace.json` tồn tại.

Chạy thêm mẫu đã được validate ở file khác (kỳ vọng `false_positive`). SC-005: đúng ít nhất 4/5
finding mẫu. Định dạng: [contracts/cli.md](./contracts/cli.md), [data-model.md](./data-model.md).
