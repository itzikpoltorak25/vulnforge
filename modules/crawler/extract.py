"""Link discovery from HTML markup."""

from urllib.parse import urljoin

from selectolax.lexbor import LexborHTMLParser

_SKIP_SCHEMES = ("javascript:", "mailto:", "tel:", "data:", "about:", "blob:")


def _usable(url: str) -> bool:
    url = url.strip()
    return bool(url) and not url.startswith("#") and not url.startswith(_SKIP_SCHEMES)


def html_links(html: str, base_url: str) -> list[tuple[str, str | None]]:
    """Absolute links found in markup, with the method when it is knowable."""
    try:
        tree = LexborHTMLParser(html)
    except Exception:  # selectolax raises on some malformed byte soup
        return []

    found: list[tuple[str, str | None]] = []
    for node in tree.css("a[href], link[href], script[src], iframe[src]"):
        raw = node.attributes.get("href") or node.attributes.get("src") or ""
        if _usable(raw):
            found.append((urljoin(base_url, raw.strip()), None))

    for node in tree.css("form[action]"):
        raw = node.attributes.get("action") or ""
        if _usable(raw):
            method = (node.attributes.get("method") or "get").upper()
            found.append((urljoin(base_url, raw.strip()), method))

    return found
