from dataclasses import dataclass
import os

@dataclass
class Settings:
    mode: str = "strict"         # 'strict' or 'balanced'
    jsonl_path: str = "output/events.jsonl"
    redact_paths: bool = False
    print_summary: bool = True
    passthrough: bool = True

    def expand(self):
        self.jsonl_path = self.jsonl_path and os.path.expanduser(self.jsonl_path)
        return self
