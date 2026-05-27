import socket
from urllib.parse import urlparse

from lib.HTTPClient import fetch_site_data
from lib.DNSScanner import DNSScanner
from lib.WhoisScanner import WhoisScanner
from lib.PortScanner import PortScanner
from lib.HTMLParser import HTMLParser
from lib.SSLChecker import SSLChecker


class SiteScanner:
    """Aggregates distributed specialized scan modules into centralized payload results."""

    @staticmethod
    def analyze(url):
        parsed_url = urlparse(url)
        domain = parsed_url.netloc or parsed_url.path

        if ":" in domain:
            domain = domain.split(":")[0]

        # Resolve primary IPv4 network host address properties
        try:
            ip_address = socket.gethostbyname(domain)
        except socket.gaierror:
            ip_address = None

        site_data = fetch_site_data(url)
        parsed_html = HTMLParser.parse(site_data["html"], domain)

        return {
            "url": url,
            "domain": domain,
            "ip": ip_address,
            "http_data": site_data,
            "dns": DNSScanner.get_records(domain),
            "whois": WhoisScanner.get_info(domain),
            "ports": PortScanner.scan(domain),
            "html_info": parsed_html,
            "ssl_info": SSLChecker.get_ssl_info(domain),
        }