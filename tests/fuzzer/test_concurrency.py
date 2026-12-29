"""The connection pool has to be as wide as the concurrency asked for."""

from modules.fuzzer.config import FuzzConfig
from modules.fuzzer.fetcher import Client
from modules.scope.models import Scope, TargetRule

SCOPE = Scope(targets=[TargetRule(host="target.test")])


async def test_pool_limits_follow_concurrency():
    config = FuzzConfig(
        targets=["http://target.test/"],
        wordlist="wordlist.txt",
        scope=SCOPE,
        rate_per_sec=100.0,
        concurrency=250,
    )

    async with Client(config) as client:
        assert client._session is not None
        assert client._session.connector.limit == 250
