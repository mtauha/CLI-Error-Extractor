import re
from typing import Dict
from .base import BaseExtractor

TERRAFORM_ERR_RE = re.compile(r"^Error: (.+)$", re.M)

class TerraformExtractor(BaseExtractor):
    domain = "terraform"

    def detect(self, stderr_text: str, stdout_text: str) -> float:
        return 0.8 if TERRAFORM_ERR_RE.search(stderr_text) else 0.0

    def extract(self, stderr_text: str, stdout_text: str) -> Dict:
        lines = [m.group(0) for m in TERRAFORM_ERR_RE.finditer(stderr_text)]
        root = lines[-1] if lines else None
        return {"error_type": "terraform_error" if root else None, "message": root, "root_line": root, "supporting": lines[:-1]}
