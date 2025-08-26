import re
from typing import Dict
from .base import BaseExtractor

NODE_ERROR_LINE_RE = re.compile(r"^(?P<etype>[A-Za-z_][\w\.]*Error):\s*(?P<msg>.+)$", re.M)
NODE_STACK_RE = re.compile(r"^\s*at\s+(?P<frame>.+?)\s+\((?P<file>[^)]+):(\d+):(\d+)\)$|^\s*at\s+(?P<file2>[^ \n:]+):(\d+):(\d+)$", re.M)
IGNORED_NODE_FRAMES = ("node:internal", "internal/", "node_modules/")

class NodeExtractor(BaseExtractor):
    domain = "node"

    def detect(self, stderr_text: str, stdout_text: str) -> float:
        if "Error:" in stderr_text or NODE_STACK_RE.search(stderr_text):
            return 0.9
        return 0.0

    def extract(self, stderr_text: str, stdout_text: str) -> Dict:
        m = NODE_ERROR_LINE_RE.search(stderr_text)
        etype = m.group('etype') if m else 'Error'
        msg = m.group('msg') if m else None
        chosen = None
        for fr in NODE_STACK_RE.finditer(stderr_text):
            file_ = fr.group('file') or fr.group('file2') or ''
            if not file_:
                continue
            if any(x in file_ for x in IGNORED_NODE_FRAMES):
                continue
            chosen = file_
            break
        root_line = m.group(0) if m else None
        sup = [chosen] if chosen else []
        return {"error_type": etype, "message": msg, "root_line": root_line, "supporting": sup}
