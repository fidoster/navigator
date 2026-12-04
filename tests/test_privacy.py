from navigator.privacy import redact


def test_removes_finnish_identity_code():
    r = redact("Student 131052-308T asked about the course.")
    assert "131052-308T" not in r.text
    assert "[IDENTITY CODE]" in r.text
    assert r.findings == {"identity code": 1}


def test_removes_new_century_signs():
    r = redact("Codes 010105A123N and 150312Y456R.")
    assert r.findings["identity code"] == 2


def test_removes_email_and_phone():
    r = redact("Contact maija.meikalainen@example.fi or +358 40 123 4567, or 040-1234567.")
    assert "@" not in r.text
    assert "123 4567" not in r.text and "1234567" not in r.text
    assert r.findings == {"email address": 1, "phone number": 2}


def test_removes_iban():
    r = redact("Pay to FI21 1234 5600 0007 85 please.")
    assert r.findings == {"IBAN": 1}


def test_keeps_ordinary_numbers():
    text = "Write a 1,500-word report by 15.12.2026 for 5 ECTS, about 2026 data."
    r = redact(text)
    assert r.text == text
    assert not r.changed


def test_summary_shape():
    r = redact("a@b.fi")
    assert r.summary() == [{"type": "email address", "count": 1}]
