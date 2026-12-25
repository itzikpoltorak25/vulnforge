import httpx
import pytest

from modules.scope.models import Scope, TargetRule
from modules.scope.scope import ScopeError, load_scope
from modules.scope.transport import OutOfScope, ScopeTransport


def scope(**overrides) -> Scope:
    data = {"targets": [{"host": "127.0.0.1", "ports": [3000], "schemes": ["http"]}]}
    data.update(overrides)
    return Scope(**data)


def test_matching_host_and_port_is_allowed():
    assert scope().allows("http://127.0.0.1:3000/api").allowed


def test_same_host_other_port_is_denied():
    verdict = scope().allows("http://127.0.0.1:8888/dashboard")
    assert not verdict.allowed
    assert "8888" in verdict.reason


def test_scheme_not_granted_is_denied():
    verdict = scope().allows("https://127.0.0.1:3000/")
    assert not verdict.allowed
    assert "https" in verdict.reason


def test_default_port_is_applied_when_url_omits_it():
    only_80 = Scope(targets=[TargetRule(host="t.test", ports=[80], schemes=["http"])])
    assert only_80.allows("http://t.test/x").allowed  # 80 implied by the scheme
    assert not only_80.allows("http://t.test:8080/x").allowed


def test_wildcard_covers_subdomains_but_not_the_apex():
    wildcard = Scope(targets=[TargetRule(host="*.example.com")])
    assert wildcard.allows("https://api.example.com/v1").allowed
    assert not wildcard.allows("https://example.com/").allowed
    assert not wildcard.allows("https://notexample.com/").allowed


def test_unknown_host_is_denied_by_default():
    verdict = Scope(targets=[TargetRule(host="in.test")]).allows("https://out.test/")
    assert not verdict.allowed
    assert "no target rule" in verdict.reason


def test_non_http_scheme_is_denied():
    assert not scope().allows("ftp://127.0.0.1:3000/file").allowed


def test_omitted_ports_means_any_port():
    any_port = Scope(targets=[TargetRule(host="t.test")])
    assert any_port.allows("https://t.test:8443/x").allowed


def test_load_scope_reads_toml(tmp_path):
    path = tmp_path / "scope.toml"
    path.write_text(
        '[[targets]]\nhost = "127.0.0.1"\nports = [3000]\nschemes = ["http"]\n'
        "\n[limits]\nrate_per_sec = 7.5\n",
        encoding="utf-8",
    )
    loaded = load_scope(path)

    assert loaded.limits.rate_per_sec == 7.5
    assert loaded.allows("http://127.0.0.1:3000/").allowed


def test_missing_scope_file_is_an_error(tmp_path):
    with pytest.raises(ScopeError, match="cannot read"):
        load_scope(tmp_path / "nope.toml")


def test_scope_without_targets_is_an_error(tmp_path):
    path = tmp_path / "scope.toml"
    path.write_text("[limits]\nrate_per_sec = 1\n", encoding="utf-8")
    with pytest.raises(ScopeError, match="not a valid scope"):
        load_scope(path)


def test_broken_toml_is_an_error(tmp_path):
    path = tmp_path / "scope.toml"
    path.write_text("[[targets\nhost = 1", encoding="utf-8")
    with pytest.raises(ScopeError, match="not valid TOML"):
        load_scope(path)


async def test_transport_lets_an_allowed_request_through():
    seen = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(str(request.url))
        return httpx.Response(200, text="ok")

    guard = ScopeTransport(scope(), httpx.MockTransport(handler))
    async with httpx.AsyncClient(transport=guard) as client:
        response = await client.get("http://127.0.0.1:3000/api")

    assert response.status_code == 200
    assert seen == ["http://127.0.0.1:3000/api"]
    assert guard.denied == []


async def test_transport_refuses_before_the_request_is_sent():
    seen = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(str(request.url))
        return httpx.Response(200)

    guard = ScopeTransport(scope(), httpx.MockTransport(handler))
    async with httpx.AsyncClient(transport=guard) as client:
        with pytest.raises(httpx.TransportError):
            await client.get("http://127.0.0.1:8888/dashboard")

    assert seen == []  # nothing reached the wire
    assert len(guard.denied) == 1
    assert "8888" in guard.denied[0]


def test_out_of_scope_is_catchable_as_a_transport_error():
    assert issubclass(OutOfScope, httpx.TransportError)
