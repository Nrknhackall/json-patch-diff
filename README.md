# JSON Patch Diff

Compare two UTF-8 JSON documents and emit deterministic RFC 6902-style `add`, `remove`, and `replace` operations. Object members are diffed recursively and property names are escaped as JSON Pointers. Arrays are intentionally replaced as a whole when they differ, keeping the output predictable without guessing element identities.

## Requirements

- Python 3.11 or later
- No dependencies or network access

## Usage

```powershell
py json_patch_diff.py before.json after.json patch.json
py json_patch_diff.py before.json after.json -
```

The operation list transforms the first document into the second under RFC 6902 semantics. Input files are never overwritten. Invalid JSON, including objects with duplicate keys, returns exit code `2`.

## Tests

```powershell
py -3.12 -m unittest discover -s tests -v
py -3.11 -m unittest discover -s tests -v
```
