import re
from typing import Dict
from .base import BaseExtractor

GENERIC_RE = re.compile(r"^(.*?(error|failed|fatal|panic|traceback).*)$", re.I | re.M)

class GenericExtractor(BaseExtractor):
    domain = "generic"

    def detect(self, stderr_text: str, stdout_text: str) -> float:
        if GENERIC_RE.search(stderr_text):
            return 0.55
        return 0.0

    def extract(self, stderr_text: str, stdout_text: str) -> Dict:
        lines = GENERIC_RE.findall(stderr_text)
        picked = lines[-1][0] if lines else None
        return {"error_type": "error", "message": picked, "root_line": picked, "supporting": []}
