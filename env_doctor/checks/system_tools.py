import shutil

def check_tool(tool_name: str) -> tuple[bool, str | None]:
    """
    Checks for the existence of a single system tool in the PATH.

    Args:
        tool_name: The name of the tool to check.

    Returns:
        A tuple containing a boolean (if found) and the path (or None).
    """
    path = shutil.which(tool_name)
    if path:
        return True, path
    return False, None