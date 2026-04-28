import ipaddress
import logging
import os
import re
from typing import Tuple

MAX_HOSTS = 100

_HOSTNAME_RE = re.compile(
    r'^(?:[a-zA-Z0-9](?:[a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?\.)*'
    r'[a-zA-Z0-9](?:[a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?$'
)

logger = logging.getLogger(__name__)


def _is_valid_address(address: str) -> bool:
    try:
        ipaddress.ip_address(address)
        return True
    except ValueError:
        pass
    return bool(_HOSTNAME_RE.match(address)) and len(address) <= 253


def _is_valid_port(port) -> bool:
    return isinstance(port, int) and not isinstance(port, bool) and 1 <= port <= 65535


def _is_safe_log_file(log_file: str, project_root: str) -> bool:
    abs_log = os.path.realpath(os.path.join(project_root, log_file))
    abs_root = os.path.realpath(project_root)
    return abs_log.startswith(abs_root + os.sep)


def validate_config(config: dict, project_root: str) -> Tuple[list, dict]:
    """
    Valida hosts e settings do config. Retorna (valid_hosts, settings).
    Hosts inválidos são logados e ignorados; o programa continua com os demais.
    """
    hosts = config.get("hosts", [])
    settings = dict(config.get("settings", {}))

    if len(hosts) > MAX_HOSTS:
        logger.warning(
            "Config contém %d hosts; limite máximo é %d. "
            "Apenas os primeiros %d serão processados.",
            len(hosts), MAX_HOSTS, MAX_HOSTS,
        )
        hosts = hosts[:MAX_HOSTS]

    log_file = settings.get("log_file", "logs/network_monitor.txt")
    if not _is_safe_log_file(log_file, project_root):
        logger.error(
            "log_file '%s' está fora do diretório do projeto (possível path traversal). "
            "Usando valor padrão 'logs/network_monitor.txt'.",
            log_file,
        )
        settings["log_file"] = "logs/network_monitor.txt"

    valid_hosts = []
    for host in hosts:
        name = host.get("name", "<sem nome>")
        address = host.get("address")

        if address is None:
            logger.error(
                "Host '%s': campo 'address' ausente — host ignorado.", name
            )
            continue

        if not _is_valid_address(str(address)):
            logger.error(
                "Host '%s': address '%s' não é um IP válido (IPv4/IPv6) "
                "nem um hostname RFC 1123 válido — host ignorado.",
                name, address,
            )
            continue

        valid_ports = []
        for p in host.get("ports", []):
            port = p.get("port")
            if not _is_valid_port(port):
                logger.error(
                    "Host '%s': porta '%s' (serviço: '%s') inválida — "
                    "deve ser um inteiro entre 1 e 65535 — porta ignorada.",
                    name, port, p.get("service", ""),
                )
                continue
            valid_ports.append(p)

        valid_host = dict(host)
        valid_host["ports"] = valid_ports
        valid_hosts.append(valid_host)

    return valid_hosts, settings
