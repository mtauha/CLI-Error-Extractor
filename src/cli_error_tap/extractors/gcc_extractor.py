import re
from typing import Dict
from .base import BaseExtractor

GCC_ERR_RE = re.compile(r"^(?P<file>[^:\n]+):(?P<line>\d+):(?P<col>\d+):\s+error:\s+(?P<msg>.+)$", re.M)

class GccClangExtractor(BaseExtractor):
    domain = "gcc_clang"

    def detect(self, stderr_text: str, stdout_text: str) -> float:
        return 0.85 if GCC_ERR_RE.search(stderr_text) else 0.0

    def extract(self, stderr_text: str, stdout_text: str) -> Dict:
        m = None
        for m in GCC_ERR_RE.finditer(stderr_text):
            pass
        if not m:
            return {}
        file = m.group('file'); line = m.group('line'); col = m.group('col'); msg = m.group('msg')
        root = f"{file}:{line}:{col}: error: {msg}"
        return {"error_type": "compile_error", "message": root, "root_line": root, "supporting": []}
