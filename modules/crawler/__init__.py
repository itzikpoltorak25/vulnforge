"""Crawler module: discovers endpoints from HTML and JavaScript."""

from modules.crawler.config import CrawlConfig
from modules.crawler.crawler import crawl
from modules.crawler.models import CrawlResult, Endpoint, RequestLog

__all__ = ["CrawlConfig", "CrawlResult", "Endpoint", "RequestLog", "crawl"]
