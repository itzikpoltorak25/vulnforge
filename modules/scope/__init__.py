"""Scope: what a scan is allowed to touch.

One gate, deny by default. Both scan modules enforce it through
`ScopeTransport`, so no code path can issue a request without passing it.
"""

from modules.scope.models import Scope, TargetRule, Verdict
from modules.scope.scope import ScopeError, load_scope
from modules.scope.transport import ScopeTransport

__all__ = [
    "Scope",
    "ScopeError",
    "ScopeTransport",
    "TargetRule",
    "Verdict",
    "load_scope",
]
