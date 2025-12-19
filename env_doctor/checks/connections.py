import socket
import subprocess
import sys
from urllib.parse import urlparse

def _check_socket(host: str, port: int, timeout: int) -> tuple[bool, str]:
    """Tries to open a socket to a given host and port."""
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True, f"Successfully connected to [cyan]{host}:{port}[/]."
    except socket.timeout:
        return False, f"[bold red]Connection timed out[/] after {timeout}s."
    except ConnectionRefusedError:
        return False, "[bold red]Connection refused[/] by host."
    except socket.gaierror:
        return False, f"[bold red]Hostname could not be resolved.[/]"
    except Exception as e:
        return False, f"[bold red]An unexpected error occurred:[/] {e}"

def _check_ping(host: str) -> tuple[bool, str]:
    """Pings a host to check for reachability."""
    # Choose ping parameters based on OS
    param = '-n' if sys.platform == 'win32' else '-c'
    command = ['ping', param, '1', host]
    
    try:
        # Use subprocess.run to execute the ping command, capturing raw bytes
        result = subprocess.run(
            command, 
            stdout=subprocess.PIPE, 
            stderr=subprocess.PIPE, 
            timeout=5
        )
        # Decode output while ignoring potential encoding errors
        stdout = result.stdout.decode(errors='ignore')
        stderr = result.stderr.decode(errors='ignore')

        if result.returncode == 0:
            return True, "Host is reachable."
        else:
            # Include stderr in the message if it's useful
            details = f" - {stderr.strip()}" if stderr.strip() else ""
            return False, f"[bold red]Host is not reachable.[/]{details}"
    except FileNotFoundError:
        return False, "[bold red]'ping' command not found.[/]"
    except subprocess.TimeoutExpired:
        return False, "[bold red]Ping command timed out.[/]"

def check(connections_to_check: list[dict]) -> list[tuple[str, bool, str]]:
    """
    Checks various network connections.
    """
    results = []
    for conn in connections_to_check:
        conn_type = conn.get("type")
        label = conn.get("label", "Unnamed Connection")
        
        success = False
        message = f"[bold red]Unknown connection type:[/] {conn_type}"

        if conn_type == 'socket':
            host = conn.get("host")
            port = conn.get("port")
            timeout = conn.get("timeout", 2)
            if host and port:
                success, message = _check_socket(host, port, timeout)
            else:
                message = "[bold red]Config error:[/] 'host' and 'port' are required for socket checks."

        elif conn_type == 'http':
            url = conn.get("url")
            timeout = conn.get("timeout", 3)
            if url:
                try:
                    parsed_url = urlparse(url)
                    host = parsed_url.hostname
                    port = parsed_url.port or (443 if parsed_url.scheme == 'https' else 80)
                    if host:
                        success, message = _check_socket(host, port, timeout)
                    else:
                        message = f"[bold red]Invalid URL:[/] Could not determine host from '{url}'"
                except Exception:
                     message = f"[bold red]Invalid URL:[/] Could not parse '{url}'"
            else:
                message = "[bold red]Config error:[/] 'url' is required for http checks."

        elif conn_type == 'ping':
            host = conn.get("host")
            if host:
                success, message = _check_ping(host)
            else:
                message = "[bold red]Config error:[/] 'host' is required for ping checks."

        results.append((label, success, message))

    return results
