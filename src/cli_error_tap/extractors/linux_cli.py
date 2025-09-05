import re
from typing import Dict, List
from .base import BaseExtractor

# Core GNU/Linux shell & CLI errors (stderr and sometimes stdout)
CMD_NOT_FOUND_RE = re.compile(
    r":\s*command not found\b|^\s*(?P<cmd>[^\s:]+):\s*not found\b", re.I | re.M
)
PERMISSION_DENIED_RE = re.compile(r"\bPermission denied\b", re.I)
NO_SUCH_FILE_RE = re.compile(r"\bNo such file or directory\b", re.I)
IS_A_DIRECTORY_RE = re.compile(r"\bIs a directory\b", re.I)
NOT_A_DIRECTORY_RE = re.compile(r"\bNot a directory\b", re.I)
INVALID_OPT_RE = re.compile(r"\b(invalid|unrecognized|unknown)\s+option\b", re.I)
MISSING_OPERAND_RE = re.compile(r"\bmissing operand\b", re.I)
ADDR_IN_USE_RE = re.compile(r"\bAddress already in use\b", re.I)
CONN_REFUSED_RE = re.compile(r"\bConnection refused\b", re.I)
OP_NOT_PERMITTED_RE = re.compile(r"\bOperation not permitted\b", re.I)
ROOT_REQUIRED_RE = re.compile(
    r"\b(must be run as root|need to be root|are not root)\b", re.I
)

# Package managers / installers
APT_UNABLE_LOCATE_RE = re.compile(r"^E:\s*Unable to locate package\b.*", re.M)
APT_LOCK_RE = re.compile(r"^E:\s*Could not get lock\b.*", re.M)
DPKG_ERR_RE = re.compile(r"^dpkg:\s*error processing\b.*", re.M)
YUM_NO_MATCH_RE = re.compile(r"No package\s+.*\s+available", re.I)
DNF_ERR_RE = re.compile(r"^Error:\s+.*", re.M)  # dnf often prints "Error: ..."
APK_ERR_RE = re.compile(r"^ERROR:\s+.*", re.M)

# Net/FS common messages sometimes on stdout (tools vary)
COMMON_STDOUT_ERR = re.compile(
    r"(Error:\s+[^\n]+|Failed:\s+[^\n]+|FATAL:\s+[^\n]+)", re.I
)


def _find_all(pattern: re.Pattern, text: str) -> List[str]:
    return [m.group(0).strip() for m in pattern.finditer(text or "")]


class LinuxCliExtractor(BaseExtractor):
    domain = "linux_cli"

    def detect(self, stderr_text: str, stdout_text: str) -> float:
        t = stderr_text or ""
        s = stdout_text or ""
        signals = [
            CMD_NOT_FOUND_RE.search(t) or CMD_NOT_FOUND_RE.search(s),
            PERMISSION_DENIED_RE.search(t) or PERMISSION_DENIED_RE.search(s),
            NO_SUCH_FILE_RE.search(t) or NO_SUCH_FILE_RE.search(s),
            INVALID_OPT_RE.search(t) or INVALID_OPT_RE.search(s),
            MISSING_OPERAND_RE.search(t) or MISSING_OPERAND_RE.search(s),
            APT_UNABLE_LOCATE_RE.search(t) or APT_UNABLE_LOCATE_RE.search(s),
            DPKG_ERR_RE.search(t) or DPKG_ERR_RE.search(s),
            YUM_NO_MATCH_RE.search(t) or YUM_NO_MATCH_RE.search(s),
            DNF_ERR_RE.search(t) or DNF_ERR_RE.search(s),
            APK_ERR_RE.search(t) or APK_ERR_RE.search(s),
            ADDR_IN_USE_RE.search(t) or ADDR_IN_USE_RE.search(s),
            CONN_REFUSED_RE.search(t) or CONN_REFUSED_RE.search(s),
            OP_NOT_PERMITTED_RE.search(t) or OP_NOT_PERMITTED_RE.search(s),
            ROOT_REQUIRED_RE.search(t) or ROOT_REQUIRED_RE.search(s),
            COMMON_STDOUT_ERR.search(s),  # some tools print errors to stdout
        ]
        hits = sum(bool(x) for x in signals)
        if hits >= 2:
            return 0.92
        if hits == 1:
            return 0.82
        return 0.0

    def extract(self, stderr_text: str, stdout_text: str) -> Dict:
        # Prefer stderr; many tools put errors there. Fallback to stdout.
        text = stderr_text.strip() or stdout_text

        # Order matters: pick the most semantically specific first.
        for pat, etype in [
            (CMD_NOT_FOUND_RE, "command_not_found"),
            (INVALID_OPT_RE, "invalid_option"),
            (MISSING_OPERAND_RE, "missing_operand"),
            (NO_SUCH_FILE_RE, "no_such_file"),
            (IS_A_DIRECTORY_RE, "is_a_directory"),
            (NOT_A_DIRECTORY_RE, "not_a_directory"),
            (PERMISSION_DENIED_RE, "permission_denied"),
            (OP_NOT_PERMITTED_RE, "operation_not_permitted"),
            (ROOT_REQUIRED_RE, "root_required"),
            (ADDR_IN_USE_RE, "address_in_use"),
            (CONN_REFUSED_RE, "connection_refused"),
            (APT_UNABLE_LOCATE_RE, "apt_unable_to_locate"),
            (APT_LOCK_RE, "apt_lock"),
            (DPKG_ERR_RE, "dpkg_error"),
            (YUM_NO_MATCH_RE, "yum_no_match"),
            (DNF_ERR_RE, "dnf_error"),
            (APK_ERR_RE, "apk_error"),
        ]:
            lines = _find_all(pat, text)
            if lines:
                root = lines[-1]
                return {
                    "error_type": etype,
                    "message": root,
                    "root_line": root,
                    "supporting": lines[-3:-1] if len(lines) > 2 else lines[:-1],
                }

        # Fallback to a generic Error:/Failed:/FATAL: in stdout if nothing matched explicitly
        lines = _find_all(COMMON_STDOUT_ERR, stdout_text)
        if lines:
            root = lines[-1]
            return {
                "error_type": "linux_cli_error",
                "message": root,
                "root_line": root,
                "supporting": lines[-3:-1] if len(lines) > 2 else lines[:-1],
            }

        return {}
