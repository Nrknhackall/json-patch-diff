"""Create deterministic RFC 6902-style operations between JSON values."""

from __future__ import annotations

import argparse
import copy
import json
import sys
from pathlib import Path
from typing import Any


def _equal(left: Any, right: Any) -> bool:
    # Python considers True == 1, but JSON booleans and numbers are distinct.
    if isinstance(left, bool) != isinstance(right, bool):
        return False
    if isinstance(left, bool) or isinstance(right, bool):
        return left == right
    if isinstance(left, (int, float)) and isinstance(right, (int, float)):
        return left == right
    if isinstance(left, dict) and isinstance(right, dict):
        return left.keys() == right.keys() and all(_equal(left[key], right[key]) for key in left)
    if isinstance(left, list) and isinstance(right, list):
        return len(left) == len(right) and all(_equal(a, b) for a, b in zip(left, right))
    if type(left) is not type(right):
        return False
    return left == right


def _escape(token: str) -> str:
    return token.replace("~", "~0").replace("/", "~1")


def _object_without_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("JSON object contains a duplicate key")
        result[key] = value
    return result


def create_patch(before: Any, after: Any) -> list[dict[str, Any]]:
    """Return add/remove/replace operations. Arrays are replaced as a whole."""
    operations: list[dict[str, Any]] = []

    def visit(old: Any, new: Any, path: str) -> None:
        if _equal(old, new):
            return
        if isinstance(old, dict) and isinstance(new, dict):
            for key in sorted(old.keys() - new.keys()):
                operations.append({"op": "remove", "path": path + "/" + _escape(key)})
            for key in sorted(old.keys() & new.keys()):
                visit(old[key], new[key], path + "/" + _escape(key))
            for key in sorted(new.keys() - old.keys()):
                operations.append({"op": "add", "path": path + "/" + _escape(key), "value": copy.deepcopy(new[key])})
            return
        if isinstance(old, list) and isinstance(new, list):
            operations.append({"op": "replace", "path": path, "value": copy.deepcopy(new)})
            return
        operations.append({"op": "replace", "path": path, "value": copy.deepcopy(new)})

    visit(before, after, "")
    return operations


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Create a deterministic JSON Patch-style structural diff.")
    parser.add_argument("before", type=Path, help="UTF-8 JSON source document")
    parser.add_argument("after", type=Path, help="UTF-8 JSON target document")
    parser.add_argument("output", help="patch output path or - for standard output")
    args = parser.parse_args(argv)
    try:
        if args.output != "-" and Path(args.output).resolve() in (args.before.resolve(), args.after.resolve()):
            raise ValueError("output must not overwrite either input file")
        before = json.loads(
            args.before.read_text(encoding="utf-8-sig"),
            object_pairs_hook=_object_without_duplicate_keys,
        )
        after = json.loads(
            args.after.read_text(encoding="utf-8-sig"),
            object_pairs_hook=_object_without_duplicate_keys,
        )
        result = create_patch(before, after)
        rendered = json.dumps(result, ensure_ascii=True, indent=2) + "\n"
        if args.output == "-":
            sys.stdout.write(rendered)
        else:
            Path(args.output).write_text(rendered, encoding="utf-8", newline="\n")
    except (OSError, UnicodeError, json.JSONDecodeError, ValueError) as exc:
        print(f"json-patch-diff: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
