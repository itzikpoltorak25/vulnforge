from modules.crawler.js import extract_endpoints


def test_fetch_call_is_found():
    src = b'fetch("/api/v1/users?role=admin");'
    assert extract_endpoints(src) == ["/api/v1/users?role=admin"]


def test_concatenation_keeps_unknowns_as_expr():
    src = b'document.location = "/login?redirect=" + redirect + "&method=oauth";'
    assert extract_endpoints(src) == ["/login?redirect=EXPR&method=oauth"]


def test_template_literal_substitution():
    src = b"axios.post(`/rest/user/login`, payload); const u = `/api/${id}/orders`;"
    assert extract_endpoints(src) == ["/rest/user/login", "/api/EXPR/orders"]


def test_absolute_and_relative_forms():
    src = b'const a = "https://cdn.test/x"; const b = "./assets/app.js"; const c = "../up";'
    assert extract_endpoints(src) == ["https://cdn.test/x", "./assets/app.js", "../up"]


def test_plain_prose_is_ignored():
    src = b'const message = "hello world"; const key = "map"; const t = "a/b";'
    assert extract_endpoints(src) == []


def test_markup_string_is_not_a_route():
    src = b"el.innerHTML = '<a href=\"/x\">go</a>';"
    assert extract_endpoints(src) == []


def test_results_are_deduped_in_order():
    src = b'fetch("/api/a"); fetch("/api/b"); fetch("/api/a");'
    assert extract_endpoints(src) == ["/api/a", "/api/b"]


def test_deeply_nested_source_does_not_raise():
    src = b"const x = " + b'"" + ' * 2000 + b'"/api/deep";'
    assert extract_endpoints(src) == ["/api/deep"]


def test_variable_base_keeps_the_path():
    src = b"const u = this.hostServer + '/api/Address';"
    assert extract_endpoints(src) == ["/api/Address"]
