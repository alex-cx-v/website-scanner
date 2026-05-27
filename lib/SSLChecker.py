import socket
import ssl


class SSLChecker:
    """Queries cryptographic host transport verification parameters."""

    @staticmethod
    def get_ssl_info(hostname):
        """Fetches, parses and builds map layouts containing remote peer SSL certificate details."""
        context = ssl.create_default_context()

        try:
            with socket.create_connection((hostname, 443), timeout=3) as sock:
                with context.wrap_socket(sock, server_hostname=hostname) as secure_sock:
                    cert = secure_sock.getpeercert()

                    issuer = dict(x[0] for x in cert.get("issuer", []))
                    subject = dict(x[0] for x in cert.get("subject", []))
                    san = [
                        item[1]
                        for item in cert.get("subjectAltName", [])
                    ]

                    return {
                        "issuer": issuer.get("commonName"),
                        "holder": subject.get("commonName"),
                        "valid_from": cert.get("notBefore"),
                        "valid_to": cert.get("notAfter"),
                        "serial_number": cert.get("serialNumber"),
                        "san_domains": san,
                    }
        except Exception as error:
            return {
                "error": str(error)
            }