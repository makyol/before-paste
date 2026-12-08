"""Replace emails, phone numbers, and API keys before text is pasted into a chat."""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass

EMAIL = re.compile(
    r"\b[A-Z0-9._%+\-]+@[A-Z0-9.\-]+\.[A-Z]{2,}\b",
    re.IGNORECASE,
)
PHONE = re.compile(
    r"(?<!\w)(?:\+\d{1,3}[\s.\-]?)?(?:\(?\d{3}\)?[\s.\-]?)\d{3}[\s.\-]?\d{4}(?!\w)"
)
INTL_PHONE = re.compile(r"(?<!\w)\+\d{1,3}(?:[\s.\-]?\d){8,14}(?!\w)")
TR_MOBILE = re.compile(r"(?<!\w)0?5\d{2}[\s.\-]?\d{3}[\s.\-]?\d{2}[\s.\-]?\d{2}(?!\w)")
PRIVATE_KEY = re.compile(
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?-----END [A-Z ]*PRIVATE KEY-----",
    re.DOTALL,
)
KEY = re.compile(
    r"\b(?:"
    r"sk-[A-Za-z0-9_\-]{20,}"
    r"|ghp_[A-Za-z0-9]{20,}"
    r"|github_pat_[A-Za-z0-9_]{20,}"
    r"|AKIA[0-9A-Z]{16}"
    r"|AIza[0-9A-Za-z_\-]{30,}"
    r"|xox[baprs]-[A-Za-z0-9\-]{10,}"
    r")\b"
)

RULES = (
    ("key", PRIVATE_KEY, "[key]"),
    ("key", KEY, "[key]"),
    ("email", EMAIL, "[email]"),
    ("phone", INTL_PHONE, "[phone]"),
    ("phone", PHONE, "[phone]"),
    ("phone", TR_MOBILE, "[phone]"),
)


@dataclass(frozen=True)
class Result:
    text: str
    counts: dict[str, int]

    @property
    def removed(self) -> int:
        return sum(self.counts.values())

    @property
    def line(self) -> str:
        return f"{self.removed} items removed"


def redact(text: str) -> Result:
    counts = {"key": 0, "email": 0, "phone": 0}

    def sub(pattern: re.Pattern[str], label: str, token: str, source: str) -> str:
        def repl(_match: re.Match[str]) -> str:
            counts[label] += 1
            return token

        return pattern.sub(repl, source)

    out = text
    for label, pattern, token in RULES:
        out = sub(pattern, label, token, out)
    return Result(out, counts)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Strip emails, phone numbers, and API keys from text. No model call."
    )
    parser.add_argument("path", nargs="?", help="File to read. Stdin when omitted.")
    args = parser.parse_args(argv)
    if args.path:
        with open(args.path, encoding="utf-8") as handle:
            raw = handle.read()
    else:
        raw = sys.stdin.read()
    if len(raw) > 1_000_000:
        print("input is too large", file=sys.stderr)
        return 2
    result = redact(raw)
    sys.stdout.write(result.text)
    if result.text and not result.text.endswith("\n"):
        sys.stdout.write("\n")
    print(result.line, file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
