import whois


class WhoisScanner:
    """Queries administrative domain registry information packages."""

    @staticmethod
    def get_info(domain):
        """Queries registration lifecycle datatypes and normalizes output arrays."""
        try:
            data = whois.whois(domain)

            def clean(field):
                if isinstance(field, list):
                    return [str(x) for x in field]
                return str(field) if field else None

            return {
                "domain": clean(data.domain_name),
                "registrar": clean(data.registrar),
                "creation_date": clean(data.creation_date),
                "expiration_date": clean(data.expiration_date),
                "name_servers": clean(data.name_servers),
                "status": clean(data.status),
                "emails": clean(data.emails),
            }
        except Exception as error:
            return {
                "error": str(error)
            }