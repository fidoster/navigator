"""Privacy shield: remove personal data before any text is sent to a model.

The guidelines forbid entering personal data into AI tools, so the
app redacts the most common identifiers locally, before the API call, and
tells the user what it removed. Names cannot be detected reliably with
patterns, so the UI also reminds users not to paste them.
"""

import re
from dataclasses import dataclass, field

# Order matters: the identity code and IBAN run before the phone pattern so
# their digits are not mistaken for phone numbers.
_PATTERNS = [
    (
        "identity code",
        # Finnish personal identity code: DDMMYY, century sign, 3 digits, check char.
        re.compile(r"\b\d{6}[-+A-FU-Y]\d{3}[0-9A-FHJ-NPR-Y]\b", re.IGNORECASE),
        "[IDENTITY CODE]",
    ),
    (
        "IBAN",
        re.compile(r"\bFI\d{2}(?:\s?\d{4}){3}\s?\d{2}\b", re.IGNORECASE),
        "[IBAN]",
    ),
    (
        "email address",
        re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"),
        "[EMAIL]",
    ),
    (
        "phone number",
        # Finnish numbers starting +358 / 00358 / 0, with optional spaces or dashes.
        re.compile(r"(?<![\w+])(?:\+358|00358|0)(?:[\s-]?\d){6,11}\b"),
        "[PHONE]",
    ),
]


@dataclass
class RedactionResult:
    text: str
    findings: dict = field(default_factory=dict)

    @property
    def changed(self) -> bool:
        return bool(self.findings)

    def summary(self) -> list:
        return [{"type": kind, "count": n} for kind, n in self.findings.items()]


def redact(text: str) -> RedactionResult:
    """Return the text with personal identifiers replaced by placeholders."""
    findings: dict = {}
    for kind, pattern, placeholder in _PATTERNS:
        text, n = pattern.subn(placeholder, text)
        if n:
            findings[kind] = findings.get(kind, 0) + n
    return RedactionResult(text=text, findings=findings)
