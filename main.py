import json
import logging
import os
import sys
import time
from datetime import datetime

# Force UTF-8 so Unicode box-drawing and status chars render correctly on Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from modules.display import print_header, print_host_result, print_summary, print_interval_wait
from modules.logger import log_result, log_separator
from modules.ping_check import ping_host
from modules.port_check import check_port
from modules.validator import validate_config

CONFIG_FILE = "config/hosts.json"


def load_config(path: str) -> dict:
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Erro: arquivo de configuração não encontrado: {path}")
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"Erro ao interpretar JSON: {e}")
        sys.exit(1)


def run_cycle(hosts: list, settings: dict) -> None:
    log_file = settings.get("log_file", "logs/network_monitor.txt")
    ping_timeout = settings.get("ping_timeout", 1)
    port_timeout = settings.get("port_timeout", 2)

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    up_count = 0

    for host in hosts:
        name = host["name"]
        address = host["address"]
        ports_cfg = host.get("ports", [])

        ping_ok, latency = ping_host(address, timeout=ping_timeout)

        port_results = [
            {
                "port": p["port"],
                "service": p["service"],
                "open": check_port(address, p["port"], timeout=port_timeout),
            }
            for p in ports_cfg
        ]

        up_count += int(ping_ok)
        print_host_result(name, address, ping_ok, latency, port_results, timestamp)
        log_result(log_file, name, address, ping_ok, latency, port_results)

    print_summary(len(hosts), up_count, len(hosts) - up_count)


def main() -> None:
    logging.basicConfig(
        level=logging.WARNING,
        format="[VALIDAÇÃO] %(levelname)s: %(message)s",
        stream=sys.stderr,
    )

    config = load_config(CONFIG_FILE)
    project_root = os.path.dirname(os.path.abspath(__file__))
    valid_hosts, settings = validate_config(config, project_root)

    if not valid_hosts:
        print("Erro: nenhum host válido encontrado na configuração. Encerrando.")
        sys.exit(1)

    interval = settings.get("interval_seconds", 0)
    log_file = settings.get("log_file", "logs/network_monitor.txt")

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print_header(timestamp)
    log_separator(log_file)

    if interval > 0:
        print(f"  Monitoramento contínuo ativo — intervalo: {interval}s\n")
        try:
            while True:
                run_cycle(valid_hosts, settings)
                print_interval_wait(interval)
                time.sleep(interval)
        except KeyboardInterrupt:
            print("\n  Monitoramento encerrado pelo usuário.\n")
    else:
        run_cycle(valid_hosts, settings)


if __name__ == "__main__":
    main()
