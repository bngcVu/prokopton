import pytest

from verifix.preprocess.mask_secrets import mask_secrets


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
