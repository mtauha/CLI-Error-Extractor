import re
from typing import Dict
from .base import BaseExtractor

# Common Windows CLI/CMD/PowerShell error patterns
IPCONFIG_ERR_RE = re.compile(
    r"^Error:\s+(?P<msg>.+)$", re.M
)  # e.g., "Error: unrecognized or incomplete command line."
NOT_RECOGNIZED_RE = re.compile(
    r"is not recognized as an internal or external command", re.I
)
ACCESS_DENIED_RE = re.compile(r"access is denied", re.I)
FILE_NOT_FOUND_RE = re.compile(r"the system cannot find the file specified", re.I)
COULD_NOT_FIND_RE = re.compile(r"could not find (?:the )?([^\r\n]+)", re.I)
FATAL_RE = re.compile(
    r"^fatal:\s+(.+)$", re.M | re.I
)  # sometimes tools on Windows print 'fatal:'


class WindowsCliExtractor(BaseExtractor):
    domain = "windows_cli"

    def detect(self, stderr_text: str, stdout_text: str) -> float:
        t = stderr_text or ""
        if IPCONFIG_ERR_RE.search(t):
            return 0.95
        if NOT_RECOGNIZED_RE.search(t):
            return 0.9
        if (
            ACCESS_DENIED_RE.search(t)
            or FILE_NOT_FOUND_RE.search(t)
            or COULD_NOT_FIND_RE.search(t)
        ):
            return 0.85
        if FATAL_RE.search(t):
            return 0.8
        # Some Windows tools write errors to stdout; check there too:
        s = stdout_text or ""
        if IPCONFIG_ERR_RE.search(s) or NOT_RECOGNIZED_RE.search(s):
            return 0.8
        return 0.0

    def extract(self, stderr_text: str, stdout_text: str) -> Dict:
        text = stderr_text if stderr_text.strip() else stdout_text

        m = IPCONFIG_ERR_RE.search(text)
        if m:
            root = f"Error: {m.group('msg').strip()}"
            return {
                "error_type": "windows_cli_error",
                "message": root,
                "root_line": root,
                "supporting": [],
            }

        if NOT_RECOGNIZED_RE.search(text):
            # Try to capture the command that failed if present on the same line
            lines = [
                ln.strip() for ln in text.splitlines() if NOT_RECOGNIZED_RE.search(ln)
            ]
            root = lines[-1] if lines else "Command is not recognized"
            return {
                "error_type": "command_not_found",
                "message": root,
                "root_line": root,
                "supporting": [],
            }

        if ACCESS_DENIED_RE.search(text):
            line = [
                ln.strip() for ln in text.splitlines() if ACCESS_DENIED_RE.search(ln)
            ][-1]
            return {
                "error_type": "access_denied",
                "message": line,
                "root_line": line,
                "supporting": [],
            }

        if FILE_NOT_FOUND_RE.search(text):
            line = [
                ln.strip() for ln in text.splitlines() if FILE_NOT_FOUND_RE.search(ln)
            ][-1]
            return {
                "error_type": "file_not_found",
                "message": line,
                "root_line": line,
                "supporting": [],
            }

        if COULD_NOT_FIND_RE.search(text):
            line = [
                ln.strip() for ln in text.splitlines() if COULD_NOT_FIND_RE.search(ln)
            ][-1]
            return {
                "error_type": "not_found",
                "message": line,
                "root_line": line,
                "supporting": [],
            }

        f = FATAL_RE.search(text)
        if f:
            root = f.group(0).strip()
            return {
                "error_type": "fatal",
                "message": root,
                "root_line": root,
                "supporting": [],
            }

        return {}
