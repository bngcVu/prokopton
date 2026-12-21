from pathlib import Path

import pytest

from verifix.preprocess.mask_secrets import mask_secrets
from verifix.tools.files import read_masked_lines


@pytest.mark.parametrize(
    "text, secret",
    [
        ('const password = "hunter2-hunter2";', "hunter2-hunter2"),
        ("apiKey: 'abcd1234efgh'", "abcd1234efgh"),
        ('{"client_secret": "zzz999yyy888"}', "zzz999yyy888"),
        ("key = sk-ant-api03-FAKEFAKEFAKEFAKE1234", "sk-ant-api03-FAKEFAKEFAKEFAKE1234"),
        ("id AKIAABCDEFGHIJKLMNOP end", "AKIAABCDEFGHIJKLMNOP"),
        ("Authorization: Bearer abcdefghij1234567890", "abcdefghij1234567890"),
        ("postgres://admin:s3cretPw@db:5432/app", "s3cretPw"),
    ],
)
def test_masks_secret(text: str, secret: str) -> None:
    masked = mask_secrets(text)
    assert secret not in masked
    assert "[REDACTED]" in masked


def test_masks_private_key_and_keeps_line_numbers() -> None:
    text = "a\n-----BEGIN PRIVATE KEY-----\nMIIabc\ndef\n-----END PRIVATE KEY-----\nb\n"
    masked = mask_secrets(text)
    assert "MIIabc" not in masked
    assert masked.count("\n") == text.count("\n")
    assert masked.splitlines()[-1] == "b"


def test_masks_unterminated_private_key() -> None:
    assert "MIIabc" not in mask_secrets("-----BEGIN RSA PRIVATE KEY-----\nMIIabc\n")


@pytest.mark.parametrize(
    "code",
    [
        "const password = req.body.password;",
        "db.query(\"SELECT * FROM u WHERE password = '\" + req.body.password + \"'\");",
        "db.query(\"SELECT * FROM u WHERE password='\"+pw+\"'\");",
        "db.query(`SELECT * FROM u WHERE token = '${req.query.token}'`);",
    ],
)
def test_keeps_vulnerable_code_intact(code: str) -> None:
    assert mask_secrets(code) == code


@pytest.mark.parametrize(
    "name, line",
    [
        (".env", "DB_PASSWORD=FakeValue12345"),
        (".env.local", "export API_KEY=FakeValue12345"),
        ("app.yml", "  password: FakeValue12345"),
        ("compose.yaml", "      - POSTGRES_PASSWORD=FakeValue12345"),
        ("app.properties", "spring.datasource.password=FakeValue12345"),
        ("Dockerfile", "ENV SECRET_KEY FakeValue12345"),
        ("deploy.sh", "TOKEN=FakeValue12345 ./run"),
        ("app.yml", 'password: "my FakeValue12345 phrase"'),
        ("unknown.cfg", "client_secret = FakeValue12345"),
    ],
)
def test_masks_unquoted_value_in_non_source_file(tmp_path: Path, name: str, line: str) -> None:
    (tmp_path / name).write_text(f"a\n{line}\nb\n", encoding="utf-8")
    lines = read_masked_lines(tmp_path, name)
    assert "FakeValue12345" not in "\n".join(lines)
    assert "[REDACTED]" in lines[1]
    assert (lines[0], lines[2]) == ("a", "b")


@pytest.mark.parametrize(
    "line",
    [
        "password: ${DB_PASSWORD}",
        "PASSWORD=$DB_PASSWORD",
        "token: {{ secrets.token }}",
        "password:",
    ],
)
def test_keeps_references_and_empty_values(tmp_path: Path, line: str) -> None:
    (tmp_path / "app.yml").write_text(line + "\n", encoding="utf-8")
    assert read_masked_lines(tmp_path, "app.yml") == [line]


@pytest.mark.parametrize("name", ["a.ts", "a.js", "a.tsx", "a.py"])
def test_source_files_keep_unquoted_expressions(tmp_path: Path, name: str) -> None:
    code = "const q = { password: req.body.password, token: getToken() };"
    (tmp_path / name).write_text(code + "\n", encoding="utf-8")
    assert read_masked_lines(tmp_path, name) == [code]
