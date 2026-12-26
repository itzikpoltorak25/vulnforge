"""The connection pool has to be as wide as the concurrency asked for."""

from modules.fuzzer.config import FuzzConfig
from modules.fuzzer.fetcher import Client
from modules.scope.models import Scope, TargetRule

SCOPE = Scope(targets=[TargetRule(host="target.test")])


def test_pool_limits_follow_concurrency():
    config = FuzzConfig(
        targets=["http://target.test/"],
        wordlist="wordlist.txt",
        scope=SCOPE,
        rate_per_sec=100.0,
        concurrency=250,
    )
    client = Client(config)
    pool = client._client._transport._pool

    # httpx defaults to 100 connections, whatever --concurrency says
    assert pool._max_connections == 250
