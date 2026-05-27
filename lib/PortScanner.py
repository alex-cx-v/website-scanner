import socket
from lib.Config import COMMON_PORTS


class PortScanner:
    """Verifies transport protocol interfaces for known endpoints."""

    @staticmethod
    def scan(host):
        """Iterates over common ports to detect listening network sockets."""
        open_ports = []

        for port in COMMON_PORTS:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(1)
            result = sock.connect_ex((host, port))

            if result == 0:
                open_ports.append(port)
            sock.close()

        return open_ports