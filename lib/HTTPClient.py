import requests
from lib.Config import TIMEOUT


def fetch_site_data(url):
    """Executes HTTP GET requests to fetch web pages, response metadata, and cookies."""
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"
        )
    }

    response = requests.get(
        url,
        timeout=TIMEOUT,
        headers=headers,
        allow_redirects=True,
    )

    h = response.headers

    # Isolate known HTTP response security headers
    security_headers = {
        "Strict-Transport-Security": h.get("Strict-Transport-Security"),
        "Content-Security-Policy": h.get("Content-Security-Policy"),
        "X-Frame-Options": h.get("X-Frame-Options"),
        "X-Content-Type-Options": h.get("X-Content-Type-Options"),
    }

    # Extract active session cookies and flags
    cookies_info = []
    for cookie in response.cookies:
        cookies_info.append({
            "name": cookie.name,
            "value": cookie.value,
            "secure": cookie.secure,
            "httponly": cookie.has_nonstandard_attr("HttpOnly"),
        })

    # Track structural multi-hop redirect chains
    redirects = [req.url for req in response.history]

    return {
        "status_code": response.status_code,
        "headers": dict(h),
        "security_headers": security_headers,
        "cookies": cookies_info,
        "redirects": redirects,
        "response_time_sec": round(response.elapsed.total_seconds(), 3),
        "page_size_kb": round(len(response.content) / 1024, 2),
        "html": response.text,
        "final_url": response.url,
    }