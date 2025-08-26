import re
from typing import Dict
from .base import BaseExtractor

SYSTEMD_FAIL_RE = re.compile(r"(Failed to start .+|Main process exited, code=.*|Unit .* entered failed state|service: Failed)", re.I)

class SystemdExtractor(BaseExtractor):
    domain = "systemd"

    def detect(self, stderr_text: str, stdout_text: str) -> float:
        return 0.75 if SYSTEMD_FAIL_RE.search(stderr_text) else 0.0

    def extract(self, stderr_text: str, stdout_text: str) -> Dict:
        lines = [m.group(0) for m in SYSTEMD_FAIL_RE.finditer(stderr_text)]
        root = lines[-1] if lines else None
        return {"error_type": "systemd_error" if root else None, "message": root, "root_line": root, "supporting": lines[:-1]}
