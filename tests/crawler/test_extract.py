from modules.crawler.extract import html_links

BASE = "http://target.test/dir/page.html"


def test_links_are_absolutised():
    html = """
    <html><body>
      <a href="/api/v1/users?x=1">u</a>
      <a href="relative.html">r</a>
      <script src="/static/app.js"></script>
      <link href="//cdn.test/s.css" rel="stylesheet">
      <iframe src="/widget"></iframe>
    </body></html>
    """
    urls = [url for url, _ in html_links(html, BASE)]
    assert "http://target.test/api/v1/users?x=1" in urls
    assert "http://target.test/dir/relative.html" in urls
    assert "http://target.test/static/app.js" in urls
    assert "http://cdn.test/s.css" in urls
    assert "http://target.test/widget" in urls


def test_forms_carry_their_method():
    html = '<form action="/login" method="post"><input name="u"></form>'
    assert html_links(html, BASE) == [("http://target.test/login", "POST")]


def test_form_without_method_defaults_to_get():
    html = '<form action="/search"></form>'
    assert html_links(html, BASE) == [("http://target.test/search", "GET")]


def test_unfollowable_schemes_are_dropped():
    html = """
    <a href="javascript:void(0)">j</a>
    <a href="mailto:x@y.test">m</a>
    <a href="#anchor">a</a>
    <a href="">e</a>
    """
    assert html_links(html, BASE) == []


def test_unclosed_tag_is_skipped_without_raising():
    assert html_links("<a href='/x'", BASE) == []
