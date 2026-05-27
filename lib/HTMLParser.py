import re
from bs4 import BeautifulSoup, Comment


class HTMLParser:
    """Extracts structural metadata, contacts, and technical tags from raw HTML."""

    @staticmethod
    def parse(html, base_domain):
        soup = BeautifulSoup(html, "html.parser")

        # Map header counts from H1 through H6
        headers_structure = {
            f"H{i}": len(soup.find_all(f"h{i}")) for i in range(1, 7)
        }

        # Scan for raw emails using regex patterns
        email_regex = r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"
        emails = list(set(re.findall(email_regex, html)))

        # Categorize links into internal vs external scopes
        all_links = [a.get("href") for a in soup.find_all("a") if a.get("href")]
        internal_links = 0
        external_links = 0

        for link in all_links:
            if link.startswith("/") or base_domain in link:
                internal_links += 1
            elif link.startswith("http"):
                external_links += 1

        # Extract information regarding input forms
        forms = soup.find_all("form")
        forms_info = []

        for form in forms:
            inputs = [
                inp.get("name") for inp in form.find_all("input") if inp.get("name")
            ]
            forms_info.append({
                "method": form.get("method", "GET").upper(),
                "action": form.get("action", "self"),
                "inputs": inputs,
            })

        # Gather plain code comments left in the HTML source code
        comments = [
            c.strip()
            for c in soup.find_all(string=lambda text: isinstance(text, Comment))
            if c and c.strip()
        ]

        # Simple signature checks for identifying CMS or tracking systems
        techs = []
        if "wp-content" in html:
            techs.append("WordPress")
        if "google-analytics" in html.lower():
            techs.append("Google Analytics")
        if "react" in html.lower():
            techs.append("React")

        meta_desc = soup.find("meta", attrs={"name": "description"})
        meta_keys = soup.find("meta", attrs={"name": "keywords"})

        return {
            "title": soup.title.string.strip() if soup.title else None,
            "description": meta_desc.get("content") if meta_desc else None,
            "keywords": meta_keys.get("content") if meta_keys else None,
            "headers_count": headers_structure,
            "internal_links": internal_links,
            "external_links": external_links,
            "emails_found": emails,
            "forms": forms_info,
            "comments": comments,
            "detected_techs": techs,
        }