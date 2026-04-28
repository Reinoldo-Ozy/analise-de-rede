from typing import List, Optional
from colorama import init, Fore, Style

init(autoreset=True)

_R = Style.RESET_ALL
_B = Style.BRIGHT
_DIM = Style.DIM

_WIDTH = 64


def _fill(label: str, fill: str = ".") -> str:
    """Pad label with fill chars up to a fixed column."""
    col = 32
    pad = max(1, col - len(label))
    return label + f" {Fore.WHITE}{_DIM}" + (fill * pad) + _R


def print_header(timestamp: str) -> None:
    bar = "═" * _WIDTH
    title = "MONITOR DE REDE"
    print(f"\n{Fore.CYAN}{_B}{bar}")
    print(f"{Fore.CYAN}{_B}{title:^{_WIDTH}}")
    print(f"{Fore.CYAN}  Sessão iniciada: {timestamp}")
    print(f"{Fore.CYAN}{_B}{bar}{_R}\n")


def print_host_result(
    host_name: str,
    address: str,
    ping_ok: bool,
    latency: Optional[float],
    port_results: List[dict],
    timestamp: str,
) -> None:
    if ping_ok:
        icon = f"{Fore.GREEN}{_B}●{_R}"
        host_color = Fore.GREEN
    else:
        icon = f"{Fore.RED}{_B}✗{_R}"
        host_color = Fore.RED

    header = f"  [{icon}] {host_color}{_B}{host_name}{_R}  {Fore.WHITE}({address}){_R}"
    ts_str = f"{Fore.WHITE}{_DIM}[{timestamp}]{_R}"
    print(f"{header}  {ts_str}")

    # Ping line
    if ping_ok:
        lat_str = f"{latency:.0f}ms" if latency is not None else "OK"
        ping_val = f"{Fore.GREEN}{_B}{lat_str}  ✓{_R}"
    else:
        ping_val = f"{Fore.RED}{_B}timeout  ✗{_R}"

    print(f"    {_fill('Ping')} {ping_val}")

    # Port lines
    for p in port_results:
        label = f"Porta {p['port']:>5}  {p['service']}"
        if p["open"]:
            status = f"{Fore.GREEN}{_B}ABERTA   ✓{_R}"
        else:
            status = f"{Fore.RED}{_B}FECHADA  ✗{_R}"
        print(f"    {_fill(label)} {status}")

    print()


def print_summary(total: int, up: int, down: int) -> None:
    bar = "─" * _WIDTH
    print(f"{Fore.CYAN}{bar}")
    up_str = f"{Fore.GREEN}{_B}{up} ativo(s){_R}"
    down_str = f"{Fore.RED}{_B}{down} inativo(s){_R}"
    print(f"  Resumo:  {up_str}  │  {down_str}  │  Total: {total}")
    print(f"{Fore.CYAN}{'═' * _WIDTH}{_R}\n")


def print_interval_wait(seconds: int) -> None:
    print(f"  {Fore.WHITE}{_DIM}Próxima verificação em {seconds}s... (Ctrl+C para sair){_R}\n")
