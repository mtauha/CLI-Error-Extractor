from .extractors.generic import GenericExtractor
from .extractors.python import PythonExtractor
from .extractors.node import NodeExtractor
from .extractors.git import GitExtractor
from .extractors.docker import DockerExtractor
from .extractors.pip_extractor import PipExtractor
from .extractors.npm_extractor import NpmExtractor
from .extractors.gcc_extractor import GccClangExtractor
from .extractors.go_rust import GoRustExtractor
from .extractors.java_extractor import JavaExtractor
from .extractors.terraform_extractor import TerraformExtractor
from .extractors.systemd_extractor import SystemdExtractor
from .extractors.windows_cli import WindowsCliExtractor
from .extractors.linux_cli import LinuxCliExtractor  # <-- ADD THIS

EXTRACTOR_CLASSES = [
    PythonExtractor,
    NodeExtractor,
    GitExtractor,
    DockerExtractor,
    PipExtractor,
    NpmExtractor,
    GccClangExtractor,
    GoRustExtractor,
    JavaExtractor,
    TerraformExtractor,
    SystemdExtractor,
    WindowsCliExtractor,
    LinuxCliExtractor,  # <-- ADD THIS before Generic
    GenericExtractor,
]


def get_extractors():
    return [cls() for cls in EXTRACTOR_CLASSES]
