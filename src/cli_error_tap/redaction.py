import re

ANSI_RE = re.compile(r"\x1B\[[0-?]*[ -/]*[@-~]")

SECRET_PATTERNS = [
    re.compile(r"(ghp_[A-Za-z0-9]{20,})"),
    re.compile(r"(AKIA[0-9A-Z]{16})"),
    re.compile(r"(ASIA[0-9A-Z]{16})"),
    re.compile(r"(AIza[0-9A-Za-z\-_]{35})"),
    re.compile(r"(eyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,})"),  # JWT-ish
]
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")
IPV4_RE = re.compile(r"\b(\d{1,3}\.){3}\d{1,3}\b")
IPV6_RE = re.compile(r"\b([0-9a-f]{0,4}:){2,7}[0-9a-f]{0,4}\b", re.I)
PATH_RE = re.compile(r"(/[^ \t\n\r\f\v:'\"]{1,200})")

def strip_ansi(s: str) -> str:
    return ANSI_RE.sub("", s)

def redact(s: str, redact_paths: bool = False) -> str:
    out = s or ""
    for pat in SECRET_PATTERNS:
        out = pat.sub("***REDACTED***", out)
    out = EMAIL_RE.sub("***@***", out)
    out = IPV4_RE.sub("***.***.***.***", out)
    out = IPV6_RE.sub("***:***:***:***", out)
    if redact_paths:
        out = PATH_RE.sub("/…", out)
    return out
