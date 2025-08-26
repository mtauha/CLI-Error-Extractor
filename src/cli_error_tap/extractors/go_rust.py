import re
from typing import Dict
from .base import BaseExtractor

GO_PANIC_RE = re.compile(r"^panic:\s+(.+)$", re.M)
RUST_PANIC_RE = re.compile(r"^thread '.*' panicked at '(?P<msg>.+)', (?P<file>[^:]+):(?P<line>\d+):(?P<col>\d+)", re.M)

class GoRustExtractor(BaseExtractor):
    domain = "go_rust"

    def detect(self, stderr_text: str, stdout_text: str) -> float:
        if GO_PANIC_RE.search(stderr_text) or RUST_PANIC_RE.search(stderr_text):
            return 0.9
        return 0.0

    def extract(self, stderr_text: str, stdout_text: str) -> Dict:
        m = RUST_PANIC_RE.search(stderr_text)
        if m:
            msg = m.group('msg')
            file = m.group('file'); line = m.group('line'); col = m.group('col')
            root = f"panic: {msg} at {file}:{line}:{col}"
            return {"error_type": "panic", "message": root, "root_line": root, "supporting": []}
        m2 = GO_PANIC_RE.search(stderr_text)
        if m2:
            root = "panic: " + m2.group(1)
            return {"error_type": "panic", "message": root, "root_line": root, "supporting": []}
        return {}
