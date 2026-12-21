# Research: quyết định kỹ thuật

## Model
- **Decision**: mặc định `claude-opus-5-5`, đổi bằng `VERIFIX_MODEL`.
- **Rationale**: model Opus hiện hành, $4 / $20 mỗi 1M token vào/ra.
- **Alternatives**: `claude-sonnet-5-5` ($2 / $10), `claude-haiku-5-5` ($0.10 / $0.50 với prompt
  đến 100K). Rẻ hơn nhiều; nên đo trên bộ eval rồi mới chọn. Ước tính trần 60.000 token/finding
  với Opus: khoảng $0.25 đến $1.20 tùy tỉ lệ vào/ra.

## Vòng lặp
- **Decision**: vòng lặp thủ công trên Messages API.
- **Rationale**: cần ghi trace từng bước, giới hạn bước và token, che secret.
- **Alternatives**: Tool Runner của SDK (beta), Managed Agents (tool cần đọc repo local).

## Lấy verdict có cấu trúc
- **Decision**: tool `submit_verdict` với `strict: true`, `tool_choice` để `auto`, validate lại
  bằng Pydantic. Ở lượt cuối, prompt yêu cầu nộp verdict ngay; không nộp thì `uncertain`.
- **Rationale**: model 5.5 không hỗ trợ ép `tool_choice`.
- **Alternatives**: parse JSON từ văn bản (dễ vỡ).

## Lưu ý API
- Gửi lại nguyên `response.content` (kể cả thinking block) và không sửa lịch sử.
- Không gửi `temperature`; đặt `effort` rõ ràng (mặc định của Opus 5.5 là `medium`).
- Kiểm tra `stop_reason` trước khi đọc nội dung; `refusal` và `max_tokens` thành `uncertain`
  kèm lý do. Phân tích lỗ hổng có thể chạm bộ lọc an toàn, nên bật `fallbacks: "default"`
  (beta `server-side-fallback-2026-07-01`).
- Retry dùng `max_retries` của SDK, không tự viết.

## Nhận diện finding A05
- **Decision**: chấp nhận theo CWE 77, 78, 79, 89, 94, 95, 943 trong metadata (không phân biệt hoa thường).
- **Rationale**: rule Semgrep có thể gắn thẻ OWASP theo bản 2021 (A03), không chỉ bản 2025.

## Tìm nơi gọi hàm (phase 2)
- **Decision**: tìm theo văn bản/regex bằng Python thuần.
- **Alternatives**: tree-sitter (chính xác hơn, thêm phụ thuộc), ripgrep (phải chạy tiến trình ngoài).

## Che secret
- **Decision**: regex cho private key, API key, token, mật khẩu gán trực tiếp; thay trong cùng
  dòng để giữ số dòng.
- **Giới hạn**: regex có thể bỏ sót; chỉ quét repo của mình hoặc repo mẫu.
