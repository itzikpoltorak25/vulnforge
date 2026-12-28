"""Endpoint extraction from JavaScript source.

Uses tree-sitter rather than regex: URLs live in specific places (fetch,
axios, location assignments) and are frequently built by string
concatenation. Unknowable values become ``EXPR`` so the result stays a valid
route template instead of a broken fragment.
"""

import re

import tree_sitter_javascript as tsjs
from tree_sitter import Language, Node, Parser

_LANGUAGE = Language(tsjs.language())
_PARSER = Parser(_LANGUAGE)

_MAX_URL_LEN = 2048
_TEMPLATE_SUBST = re.compile(r"\$\{[^}]*\}")


def _literal(node: Node, src: bytes) -> str:
    raw = src[node.start_byte : node.end_byte].decode("utf-8", "replace")
    if node.type == "template_string":
        return _TEMPLATE_SUBST.sub("EXPR", raw[1:-1])
    inner = raw[1:-1]
    return inner.replace("\\/", "/").replace('\\"', '"').replace("\\'", "'").replace("\\\\", "\\")


def _concat(node: Node, src: bytes) -> str | None:
    """Flatten a `+` expression iteratively, substituting EXPR for unknowns.

    Iterative because minified bundles chain thousands of concatenations and a
    recursive walk would blow the interpreter stack.
    """
    parts: list[str] = []
    stack: list[Node] = [node]
    while stack:
        current = stack.pop()
        if current.type in ("string", "template_string"):
            parts.append(_literal(current, src))
        elif current.type == "parenthesized_expression" and current.named_children:
            stack.append(current.named_children[0])
        elif current.type == "binary_expression":
            op = current.child_by_field_name("operator")
            left = current.child_by_field_name("left")
            right = current.child_by_field_name("right")
            if op is None or left is None or right is None or op.text != b"+":
                return None
            stack.append(right)  # LIFO: left is popped first, order preserved
            stack.append(left)
        else:
            parts.append("EXPR")

    if all(p == "EXPR" for p in parts):
        return None
    return "".join(parts)


def _looks_like_route(value: str) -> bool:
    if not value or len(value) > _MAX_URL_LEN:
        return False
    if any(c.isspace() for c in value):
        return False
    if value.startswith(("http://", "https://")):
        return True
    if value.startswith("//"):  # protocol-relative, urljoin handles it
        return True
    if value.startswith("/"):
        return len(value) > 1
    if value.startswith("EXPR/"):  # a variable base: hostServer + '/api/x'
        return True
    return value.startswith(("./", "../"))


def extract_endpoints(source: bytes) -> list[str]:
    """Route-looking strings found anywhere in a JS file, deduped, in order."""
    tree = _PARSER.parse(source)
    found: list[str] = []
    seen: set[str] = set()

    # Iterative walk: minified bundles nest deep enough to blow the C stack.
    stack: list[Node] = [tree.root_node]
    while stack:
        node = stack.pop()
        parent = node.parent
        in_concat = parent is not None and parent.type == "binary_expression"

        value: str | None = None
        if node.type == "binary_expression" and not in_concat:
            value = _concat(node, source)
        elif node.type in ("string", "template_string") and not in_concat:
            value = _literal(node, source)

        if value is not None and _looks_like_route(value):
            value = value.removeprefix("EXPR")  # a variable base is the origin
            if value not in seen:
                seen.add(value)
                found.append(value)

        stack.extend(reversed(node.children))

    return found
