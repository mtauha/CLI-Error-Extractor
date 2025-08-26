import re
from typing import Dict
from .base import BaseExtractor

NPM_ERR_RE = re.compile(r"^npm ERR! (.+)$", re.M)
YARN_ERR_RE = re.compile(r"^error (.+)$", re.M|re.I)
NPM_CODE_RE = re.compile(r"npm ERR! code (\w+)", re.M)

class NpmExtractor(BaseExtractor):
    domain = "npm"

    def detect(self, stderr_text: str, stdout_text: str) -> float:
        if NPM_ERR_RE.search(stderr_text):
            return 0.8
        if YARN_ERR_RE.search(stderr_text):
            return 0.7
        return 0.0

    def extract(self, stderr_text: str, stdout_text: str) -> Dict:
        lines = [m.group(0) for m in NPM_ERR_RE.finditer(stderr_text)]
        code = NPM_CODE_RE.search(stderr_text)
        root = lines[-1] if lines else None
        if not root:
            m = YARN_ERR_RE.search(stderr_text)
            root = m.group(0) if m else None
        etype = f"npm_{code.group(1).lower()}" if code else ("npm_error" if root else None)
        return {"error_type": etype, "message": root, "root_line": root, "supporting": lines[-3:-1] if len(lines)>2 else lines[:-1]}
