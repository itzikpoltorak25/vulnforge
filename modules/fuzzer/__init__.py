"""Fuzzer module: discovers endpoints the crawler never linked."""

from modules.fuzzer.config import FuzzConfig
from modules.fuzzer.fuzzer import fuzz
from modules.fuzzer.models import FuzzRequest, FuzzResult, Hit

__all__ = ["FuzzConfig", "FuzzRequest", "FuzzResult", "Hit", "fuzz"]
