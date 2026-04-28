import subprocess
import platform
import re
from typing import Optional, Tuple


def ping_host(address: str, timeout: int = 1) -> Tuple[bool, Optional[float]]:
    """Return (is_alive, latency_ms). Latency is None when host is unreachable."""
    system = platform.system().lower()
    if system == "windows":
        cmd = ["ping", "-n", "1", "-w", str(timeout * 1000), address]
    else:
        cmd = ["ping", "-c", "1", "-W", str(timeout), address]

    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout + 3,
        )
        if result.returncode != 0:
            return False, None

        # Matches "time=14ms", "time<1ms", "tempo=14ms" (PT-BR Windows)
        match = re.search(r'[Tt](?:empo|ime)[=<](\d+)', result.stdout)
        latency = float(match.group(1)) if match else None
        return True, latency

    except subprocess.TimeoutExpired:
        return False, None
    except Exception:
        return False, None
