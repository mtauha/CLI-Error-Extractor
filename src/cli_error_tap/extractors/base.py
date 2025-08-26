from typing import Dict

class BaseExtractor:
    domain = "generic"

    def detect(self, stderr_text: str, stdout_text: str) -> float:
        return 0.0

    def extract(self, stderr_text: str, stdout_text: str) -> Dict:
        return {}
