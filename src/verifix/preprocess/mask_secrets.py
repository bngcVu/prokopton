"""Che secret trước khi nội dung được gửi cho LLM (constitution III).

Luôn che trên toàn bộ file rồi mới cắt đoạn: private key bị cắt mất dòng BEGIN sẽ không nhận ra.
Số dòng được giữ nguyên. Regex có thể bỏ sót (xem research.md).
"""

import re
from pathlib import Path

REDACTED = "[REDACTED]"

# Đuôi file mã nguồn: ở đây giá trị không có dấu nháy là biểu thức, không phải secret.
_SOURCE_SUFFIXES = frozenset(
    ".cjs .cs .cts .go .html .java .js .jsx .mjs .mts "
    ".php .py .rb .sql .svelte .ts .tsx .vue".split()
)
_SECRET_NAME = r"(?:password|passwd|pwd|secret|token|api[_-]?key|private[_-]?key)"

_PRIVATE_KEY = re.compile(
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?(?:-----END [A-Z ]*PRIVATE KEY-----|\Z)", re.DOTALL
)

_TOKENS = re.compile(
    r"sk-[A-Za-z0-9_\-]{16,}"
    r"|AKIA[0-9A-Z]{16}"
    r"|gh[pousr]_[A-Za-z0-9]{20,}"
    r"|AIza[0-9A-Za-z_\-]{30,}"
    r"|xox[baprs]-[A-Za-z0-9\-]{10,}"
    r"|eyJ[A-Za-z0-9_\-]{8,}\.[A-Za-z0-9_\-]{8,}\.[A-Za-z0-9_\-]{8,}"
)

# Giá trị không chứa khoảng trắng, dấu nháy hay `${`, để không che mất đoạn nối chuỗi
# trong câu truy vấn: đó chính là bằng chứng của lỗi injection.
_ASSIGNMENT = re.compile(
    rf"""(?P<head>{_SECRET_NAME}[\w-]*"""
    r"""["']?\s*[:=]\s*(?P<quote>["'`]))"""
    r"""(?P<value>(?:(?!\$\{)[^"'`\s]){4,})(?P=quote)""",
    re.IGNORECASE,
)

# File cấu hình (.env, YAML, Dockerfile...): che cả phần còn lại của dòng, có hay không dấu nháy.
# Chừa giá trị rỗng, ký hiệu khối YAML và tham chiếu biến như `${X}`, `$X`, `{{ x }}`.
_CONFIG_ASSIGNMENT = re.compile(
    rf"""(?P<head>(?:^[ \t]*(?:ENV|ARG)[ \t]+[\w.-]*?{_SECRET_NAME}[\w.-]*[ \t]+"""
    rf"""|{_SECRET_NAME}[\w.-]*["']?[ \t]*[:=][ \t]*))"""
    r"""(?!["']?(?:\$\{[^}\n]*\}|\$[A-Za-z_]\w*|\{\{[^\n]*\}\})["',]?[ \t\r]*$)"""
    r"""(?![|>][+-]?[ \t\r]*$)"""
    r"""(?P<value>[^ \t\r\n][^\r\n]*)""",
    re.IGNORECASE | re.MULTILINE,
)

_BEARER = re.compile(r"(?P<head>\bBearer\s+)[A-Za-z0-9._~+/\-]{16,}=*")
_URL_PASSWORD = re.compile(r"(?P<head>\b[a-z][a-z0-9+.\-]*://[^\s:/@\"']+:)[^\s@/\"'$]+(?=@)")


def _redact_lines(match: re.Match[str]) -> str:
    return "\n".join(REDACTED for _ in match.group(0).split("\n"))


def is_source_code(path: Path) -> bool:
    return path.suffix.lower() in _SOURCE_SUFFIXES


def mask_secrets(text: str, *, config_file: bool = False) -> str:
    """`config_file=True` cho file không phải mã nguồn: che cả giá trị không có dấu nháy."""
    text = _PRIVATE_KEY.sub(_redact_lines, text)
    if config_file:
        text = _CONFIG_ASSIGNMENT.sub(lambda m: m["head"] + REDACTED, text)
    text = _ASSIGNMENT.sub(lambda m: f"{m['head']}{REDACTED}{m['quote']}", text)
    text = _BEARER.sub(lambda m: m["head"] + REDACTED, text)
    text = _URL_PASSWORD.sub(lambda m: m["head"] + REDACTED, text)
    return _TOKENS.sub(REDACTED, text)
