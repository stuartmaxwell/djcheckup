"""DJ Checkup CLI package."""

from importlib.metadata import version

from djcheckup.api import run_checks
from djcheckup.outputs import SiteCheckResultDict

__all__ = ["SiteCheckResultDict", "__version__", "run_checks"]

__version__ = version("djcheckup")
