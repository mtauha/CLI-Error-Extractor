import re
from typing import Dict
from .base import BaseExtractor

DOCKER_LINE_RE = re.compile(r"(Error response from daemon: .+|failed to (build|solve).+|executor failed .*|COPY failed: .+|returned a non-zero code: \d+)", re.I)

class DockerExtractor(BaseExtractor):
    domain = "docker"

    def detect(self, stderr_text: str, stdout_text: str) -> float:
        return 0.9 if DOCKER_LINE_RE.search(stderr_text) else 0.0

    def extract(self, stderr_text: str, stdout_text: str) -> Dict:
        all_lines = [m.group(0) for m in DOCKER_LINE_RE.finditer(stderr_text)]
        root_line = all_lines[-1] if all_lines else None
        sup = all_lines[-3:-1] if len(all_lines) > 2 else all_lines[:-1]
        return {"error_type": "docker_error" if root_line else None, "message": root_line, "root_line": root_line, "supporting": sup}
