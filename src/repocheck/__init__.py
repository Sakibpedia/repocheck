"""repocheck: audit public-repo basics."""

from .checks import Check, check_repo

__version__ = "0.1.0"
__all__ = ["Check", "check_repo", "__version__"]
