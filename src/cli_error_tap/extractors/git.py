import re
from typing import Dict
from .base import BaseExtractor

GIT_FATAL_RE = re.compile(r"^(fatal: .+)$", re.M)
GIT_ERROR_RE = re.compile(r"^(error: .+)$", re.M)

class GitExtractor(BaseExtractor):
    domain = "git"

    def detect(self, stderr_text: str, stdout_text: str) -> float:
        if GIT_FATAL_RE.search(stderr_text) or GIT_ERROR_RE.search(stderr_text):
            return 0.95
        return 0.0

    def extract(self, stderr_text: str, stdout_text: str) -> Dict:
        fatals = GIT_FATAL_RE.findall(stderr_text)
        errors = GIT_ERROR_RE.findall(stderr_text)
        root_line = fatals[-1] if fatals else (errors[-1] if errors else None)
        etype = "fatal" if fatals else ("error" if errors else None)
        msg = root_line
        return {"error_type": etype, "message": msg, "root_line": root_line, "supporting": []}
