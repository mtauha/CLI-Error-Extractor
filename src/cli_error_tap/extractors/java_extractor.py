import re
from typing import Dict
from .base import BaseExtractor

JAVA_EXC_RE = re.compile(r'^Exception in thread ".*" (?P<etype>[\w\.]+): (?P<msg>.+)$', re.M)
MAVEN_ERR_RE = re.compile(r"^\[ERROR\] (.+)$", re.M)
GRADLE_FAIL_RE = re.compile(r"^\* What went wrong:\s*$", re.M)

class JavaExtractor(BaseExtractor):
    domain = "java"

    def detect(self, stderr_text: str, stdout_text: str) -> float:
        if JAVA_EXC_RE.search(stderr_text) or MAVEN_ERR_RE.search(stderr_text) or GRADLE_FAIL_RE.search(stderr_text):
            return 0.85
        return 0.0

    def extract(self, stderr_text: str, stdout_text: str) -> Dict:
        m = JAVA_EXC_RE.search(stderr_text)
        if m:
            etype = m.group('etype'); msg = m.group('msg')
            root = f"{etype}: {msg}"
            return {"error_type": etype, "message": root, "root_line": root, "supporting": []}
        lines = [x.group(0) for x in MAVEN_ERR_RE.finditer(stderr_text)]
        if lines:
            root = lines[-1]
            return {"error_type": "maven_error", "message": root, "root_line": root, "supporting": lines[-3:-1] if len(lines)>2 else lines[:-1]}
        if GRADLE_FAIL_RE.search(stderr_text):
            return {"error_type": "gradle_error", "message": "* What went wrong", "root_line": "* What went wrong", "supporting": []}
        return {}
