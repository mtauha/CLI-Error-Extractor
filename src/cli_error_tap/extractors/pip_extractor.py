import re
from typing import Dict
from .base import BaseExtractor

PIP_ERR_RE = re.compile(r"^ERROR: (.+)$", re.M)
PIP_NO_MATCH_RE = re.compile(r"Could not find a version that satisfies the requirement (.+)", re.I)
PIP_NO_MODULE_RE = re.compile(r"ModuleNotFoundError: No module named '([^']+)'", re.I)

class PipExtractor(BaseExtractor):
    domain = "pip"

    def detect(self, stderr_text: str, stdout_text: str) -> float:
        if PIP_ERR_RE.search(stderr_text):
            return 0.8
        return 0.0

    def extract(self, stderr_text: str, stdout_text: str) -> Dict:
        root = None
        m = PIP_ERR_RE.findall(stderr_text)
        if m:
            root = "ERROR: " + m[-1]
        no_match = PIP_NO_MATCH_RE.search(stderr_text)
        if no_match:
            root = no_match.group(0)
        no_mod = PIP_NO_MODULE_RE.search(stderr_text)
        if no_mod and not root:
            root = f"ModuleNotFoundError: No module named '{no_mod.group(1)}'"
        return {"error_type": "pip_error" if root else None, "message": root, "root_line": root, "supporting": []}
