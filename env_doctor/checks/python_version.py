import sys
from packaging.specifiers import SpecifierSet
from packaging.version import Version

def check(required_version_spec: str) -> tuple[bool, str]:
    """
    Checks if the current Python version matches the required specifier.

    Args:
        required_version_spec: A PEP 440 version specifier string (e.g., ">=3.8").

    Returns:
        A tuple containing a boolean for success and a message string.
    """
    try:
        spec = SpecifierSet(required_version_spec)
    except Exception as e:
        return False, f"[bold red]Invalid version specifier[/] '{required_version_spec}': {e}"

    current_version_str = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
    current_version = Version(current_version_str)

    if current_version in spec:
        message = f"Version [bold green]{current_version_str}[/] matches requirement '[bold cyan]{required_version_spec}[/]'."
        return True, message
    else:
        message = f"Version [bold red]{current_version_str}[/] does not match requirement '[bold cyan]{required_version_spec}[/]'."
        return False, message
