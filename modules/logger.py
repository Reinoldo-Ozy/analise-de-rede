import os
from datetime import datetime
from typing import List, Optional


def log_result(
    log_file: str,
    host_name: str,
    address: str,
    ping_ok: bool,
    latency: Optional[float],
    port_results: List[dict],
) -> None:
    os.makedirs(os.path.dirname(log_file), exist_ok=True)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    ping_str = f"UP ({latency:.0f}ms)" if ping_ok and latency is not None else ("UP" if ping_ok else "DOWN")
    parts = [f"[{timestamp}] {host_name} ({address}) | PING: {ping_str}"]

    for p in port_results:
        state = "OPEN" if p["open"] else "CLOSED"
        parts.append(f"{p['service']}({p['port']}): {state}")

    line = " | ".join(parts)
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def log_separator(log_file: str) -> None:
    os.makedirs(os.path.dirname(log_file), exist_ok=True)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    bar = "=" * 72
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(f"\n{bar}\n[{timestamp}] NOVA SESSÃO DE MONITORAMENTO\n{bar}\n")
