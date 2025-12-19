import sys
import subprocess
import os
import tomli
from packaging.requirements import Requirement
from packaging.version import Version

def _get_installed_packages() -> dict[str, Version]:
    """
    Gets all installed packages in the current environment using 'pip freeze'.
    """
    # Using sys.executable ensures we use the pip from the correct environment
    process = subprocess.run(
        [sys.executable, '-m', 'pip', 'freeze'],
        capture_output=True,
        text=True,
    )
    if process.returncode != 0:
        return {} # Could not get installed packages

    installed_packages = {}
    for line in process.stdout.strip().split('\n'):
        if '==' in line:
            try:
                name, version_str = line.split('==', 1)
                installed_packages[name.lower()] = Version(version_str)
            except Exception:
                continue # Ignore malformed lines
    return installed_packages

def _parse_requirements_txt(path: str) -> list[Requirement]:
    """Parses a requirements.txt file."""
    if not os.path.exists(path):
        return []
    
    requirements = []
    with open(path, 'r') as f:
        for line in f:
            line = line.strip()
            # Ignore comments, empty lines, and editable installs
            if line and not line.startswith('#') and not line.startswith('-e'):
                try:
                    requirements.append(Requirement(line))
                except Exception:
                    continue # Ignore invalid requirement lines
    return requirements

def _parse_pyproject_toml(path: str) -> list[Requirement]:
    """Parses a pyproject.toml file for project dependencies."""
    if not os.path.exists(path):
        return []
        
    try:
        with open(path, "rb") as f:
            data = tomli.load(f)
        
        deps = data.get("project", {}).get("dependencies", [])
        return [Requirement(dep) for dep in deps]
    except Exception:
        return [] # Failed to parse

def check(config: dict) -> tuple[bool, str]:
    """
    Checks if dependencies specified in a file are installed correctly.
    """
    file_path = config.get("file")
    if not file_path:
        return False, "[bold red]Config error:[/] 'file' not specified for dependencies check."

    if not os.path.exists(file_path):
        return False, f"[bold red]File not found:[/] {file_path}"

    # Get required and installed packages
    if file_path.endswith("pyproject.toml"):
        required_packages = _parse_pyproject_toml(file_path)
    else: # Assume requirements.txt
        required_packages = _parse_requirements_txt(file_path)
    
    if not required_packages:
        return True, f"No dependencies found in {file_path} to check."

    installed_packages = _get_installed_packages()
    
    errors = []
    for req in required_packages:
        req_name_lower = req.name.lower()
        
        # Check if installed
        if req_name_lower not in installed_packages:
            errors.append(f"  - [bold red]Missing:[/] {req.name}")
            continue
            
        # Check version specifier
        installed_version = installed_packages[req_name_lower]
        if not req.specifier.contains(installed_version):
            errors.append(
                f"  - [bold red]Mismatch:[/] {req.name} (installed: {installed_version}, required: {req.specifier})"
            )

    if not errors:
        return True, f"All {len(required_packages)} dependencies from [cyan]{file_path}[/] are installed correctly."
    else:
        message = f"Found {len(errors)} dependency issues in [cyan]{file_path}[/]:\n" + "\n".join(errors)
        return False, message
