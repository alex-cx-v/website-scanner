import dns.resolver


class DNSScanner:
    """Performs DNS lookups for specific domain records."""

    @staticmethod
    def get_records(domain, record_type="A"):
        """Resolves DNS records and returns them as a list of strings."""
        try:
            answers = dns.resolver.resolve(domain, record_type)
            return [str(rdata) for rdata in answers]
        except Exception as error:
            return [f"Error: {error}"]