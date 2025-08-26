import re
from typing import Dict
from .base import BaseExtractor

PY_TRACE_RE = re.compile(r"Traceback \(most recent call last\):")
PY_LAST_EXCEPTION_RE = re.compile(r"^(?P<etype>[A-Za-z_][\w\.]*?(?:Error|Exception)):\s*(?P<msg>.+)$", re.M)
PY_TOP_FRAME_RE = re.compile(r'^\s*File "(?P<file>[^"]+)", line (?P<line>\d+), in (?P<func>.+)$', re.M)

class PythonExtractor(BaseExtractor):
    domain = "python"

    def detect(self, stderr_text: str, stdout_text: str) -> float:
        return 0.99 if PY_TRACE_RE.search(stderr_text) else 0.0

    def extract(self, stderr_text: str, stdout_text: str) -> Dict:
        lines = stderr_text.splitlines()
        try_start = None
        for i, line in enumerate(lines):
            if line.strip().startswith("Traceback (most recent call last):"):
                try_start = i
        if try_start is None:
            return {}
        block = "\\n".join(lines[try_start:])
        m = PY_LAST_EXCEPTION_RE.search(block)
        etype = m.group('etype') if m else None
        msg = m.group('msg') if m else None
        top = PY_TOP_FRAME_RE.findall(block)
        topframe = top[-1] if top else None
        root_line = m.group(0) if m else None
        sup = []
        if topframe:
            f, ln, func = topframe
            sup = [f"{f}:{ln} in {func.strip()}"]
        return {"error_type": etype, "message": msg, "root_line": root_line, "supporting": sup}
