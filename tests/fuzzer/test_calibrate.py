from modules.fuzzer.calibrate import Baseline, build_baseline


class FakeClient:
    """Minimal stand-in: returns whatever the factory says for a URL."""

    def __init__(self, factory):
        self._factory = factory
        self.requested: list[str] = []

    async def get(self, url):
        self.requested.append(url)
        return self._factory(url)


def response(url, status, body, length=None):
    from modules.fuzzer.fetcher import Response

    size = length if length is not None else len(body)
    return Response(url=url, status=status, length=size, text=body)


def log(url, status, length):
    from modules.fuzzer.models import FuzzRequest

    return FuzzRequest(url=url, status=status, bytes=length)


async def test_stable_catch_all_is_a_clean_baseline():
    def factory(url):
        return response(url, 200, "spa shell"), log(url, 200, 9)

    baseline, logs = await build_baseline(FakeClient(factory), "http://t.test/api", 5)

    assert baseline.samples == 5
    assert baseline.statuses == {200}
    assert baseline.noisy is False
    assert len(logs) == 5
    assert baseline.is_wildcard(response("http://t.test/x", 200, "spa shell"))


async def test_different_length_means_a_real_hit():
    def factory(url):
        return response(url, 200, "spa shell"), log(url, 200, 9)

    baseline, _ = await build_baseline(FakeClient(factory), "http://t.test/", 3)
    assert not baseline.is_wildcard(response("http://t.test/real", 200, "a much longer admin page"))


async def test_noisy_catch_all_falls_back_to_status_matching():
    counter = {"n": 0}

    def factory(url):
        counter["n"] += 1
        body = f"reflected: {url}" + "x" * counter["n"]  # server-side varying body
        return response(url, 200, body), log(url, 200, len(body))

    baseline, _ = await build_baseline(FakeClient(factory), "http://t.test/", 4)

    assert baseline.noisy is True
    assert baseline.is_wildcard(response("http://t.test/anything", 200, "different body"))
    assert not baseline.is_wildcard(response("http://t.test/anything", 404, "different body"))


async def test_connection_errors_do_not_count_as_samples():
    def factory(url):
        from modules.fuzzer.fetcher import Response

        return Response(url=url, status=None, length=0, text=None, error="boom"), log(url, None, 0)

    baseline, logs = await build_baseline(FakeClient(factory), "http://t.test/", 3)

    assert baseline.samples == 0
    assert len(logs) == 3
    assert not baseline.is_wildcard(response("http://t.test/x", 200, "body"))


async def test_probe_paths_are_random():
    def factory(url):
        return response(url, 404, "nope"), log(url, 404, 4)

    client = FakeClient(factory)
    await build_baseline(client, "http://t.test/api", 4)

    tails = [url.rsplit("/", 1)[-1] for url in client.requested]
    assert len(set(tails)) == 4
    assert all(len(tail) == 32 for tail in tails)


def test_empty_baseline_filters_nothing():
    baseline = Baseline()
    assert not baseline.is_wildcard(response("http://t.test/x", 200, "anything"))


def test_noise_property_is_a_function_of_the_samples():
    baseline = Baseline(statuses={404, 500}, lengths={9}, samples=2)
    assert baseline.noisy is True
