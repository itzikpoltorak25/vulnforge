from modules.crawler.frontier import Frontier, normalize, query_params


def test_normalize_canonicalises_noise():
    assert (
        normalize("HTTP://Example.TEST:80/a//b/?z=1&a=2#frag") == "http://example.test/a/b?a=2&z=1"
    )


def test_normalize_keeps_non_default_port():
    assert normalize("https://example.test:8443/x") == "https://example.test:8443/x"


def test_normalize_rejects_unfetchable():
    assert normalize("mailto:a@b.test") is None
    assert normalize("/relative/only") is None
    assert normalize("javascript:void(0)") is None


def test_query_params_are_sorted_and_deduped():
    assert query_params("http://a.test/x?b=1&a=2&b=3") == ["a", "b"]


def test_frontier_dedupes_and_scopes():
    frontier = Frontier("http://a.test/", max_depth=2)
    assert frontier.push("http://a.test/one", depth=1, parent=None) is True
    assert frontier.push("http://a.test/one/", depth=1, parent=None) is False
    assert frontier.push("http://other.test/one", depth=1, parent=None) is False


def test_frontier_respects_depth():
    frontier = Frontier("http://a.test/", max_depth=1)
    assert frontier.push("http://a.test/deep", depth=2, parent=None) is False


def test_frontier_pops_in_fifo_order():
    frontier = Frontier("http://a.test/", max_depth=3)
    for name in ("one", "two", "three"):
        frontier.push(f"http://a.test/{name}", depth=1, parent=None)
    assert [item.url for item in frontier.pop_batch(2)] == [
        "http://a.test/one",
        "http://a.test/two",
    ]
    assert len(frontier) == 1
