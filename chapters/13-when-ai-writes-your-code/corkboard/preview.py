import re
import urllib.request
from urllib.parse import urlsplit

ALLOWED = {("localhost", 6066)}

class NoRedirects(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None

def title_of(url):
    parts = urlsplit(url)
    if parts.scheme not in ("http", "https"):
        raise ValueError("only web links can be previewed")
    if (parts.hostname, parts.port) not in ALLOWED:
        raise ValueError("this site is not on the preview list")
    opener = urllib.request.build_opener(NoRedirects)
    with opener.open(url, timeout=3) as response:
        html = response.read(20_000).decode(errors="replace")
    found = re.search(r"<title>(.*?)</title>", html, re.S | re.I)
    return found.group(1).strip() if found else url
