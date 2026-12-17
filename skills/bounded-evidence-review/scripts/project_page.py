"""Produce valid, count- and UTF-8-byte-bounded pages of local JSON evidence."""
import argparse
import json
import re
import sys
from pathlib import Path


class _DecimalToken:
    """Keep the JSON decoder's original decimal token, not a rounded float."""

    def __init__(self, token):
        self.token = token


def unique_object(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("duplicate member name")
    return obj


def reject_constant(token):
    raise ValueError("nonstandard numeric constant")


def encode(value):
    return json.dumps(value, ensure_ascii=True, separators=(",", ":"),
                      allow_nan=False).encode("utf-8")


def encoded_value(value, chars):
    if isinstance(value, _DecimalToken):
        # Only the numeric grammar may bypass string escaping, even for direct callers.
        if not re.fullmatch(r"-?(?:0|[1-9][0-9]*)(?:[.][0-9]+)?(?:[eE][+-]?[0-9]+)?", value.token):
            raise ValueError("invalid decimal token")
        return value.token.encode("ascii")
    return encode(preview(value, chars))


def preview(value, chars):
    if isinstance(value, (dict, list)):
        return {"type": type(value).__name__, "count": len(value)}
    if isinstance(value, str):
        return {"text": value[:chars], "characters": len(value),
                "truncated": len(value) > chars}
    if value is None or isinstance(value, (bool, int, float)):
        return value
    raise ValueError("unsupported value type")


def project(data, collection, fields, offset=0, limit=8, max_bytes=4096, chars=160,
            *, strict_fields=False):
    if offset < 0 or limit < 1 or max_bytes < 1 or chars < 1:
        raise ValueError("offset must be nonnegative; limits must be positive")
    if not fields or len(set(fields)) != len(fields) or any(not isinstance(f, str) or not f for f in fields):
        raise ValueError("choose distinct nonempty fields")
    if not isinstance(data, dict) or collection not in data:
        raise ValueError("expected an object with the requested collection")
    rows = data[collection]
    if not isinstance(rows, list) or any(not isinstance(r, dict) for r in rows):
        raise ValueError("collection must contain only object records")
    if offset > len(rows):
        raise ValueError("offset exceeds collection length")
    if rows:
        unseen = set(fields)
        for row in rows:
            if strict_fields and any(field not in row for field in fields):
                raise ValueError("required field absent from a record")
            unseen.difference_update(row)
            if not unseen and not strict_fields:
                break
        if unseen:
            raise ValueError("unknown field in nonempty collection")

    def prefix(count):
        end = offset + count
        meta = {"total": len(rows), "offset": offset, "returned": count,
                "has_more": end < len(rows),
                "next_offset": end if end < len(rows) else None}
        return encode(meta)[:-1] + b',"rows":['

    # Encode each row once. The envelope changes as cursor/count widths change.
    suffix = b"]}\n"
    keys = [(field, encode(field) + b":") for field in fields]
    selected = []
    size = 0
    for pos in range(offset, min(len(rows), offset + limit)):
        row = rows[pos]
        item = b"{" + b",".join(key + encoded_value(row[field], chars)
                                for field, key in keys if field in row) + b"}"
        candidate_size = size + len(item) + int(bool(selected))
        if len(prefix(len(selected) + 1)) + candidate_size + len(suffix) > max_bytes:
            break
        selected.append(item)
        size = candidate_size
    result = prefix(len(selected)) + b",".join(selected) + suffix
    if len(result) > max_bytes or (offset < len(rows) and not selected):
        raise ValueError("budget cannot fit a progressing page; choose fewer fields or more bytes")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--collection", required=True)
    parser.add_argument("--fields", required=True)
    parser.add_argument("--strict-fields", action="store_true",
                        help="require each selected field on every record")
    parser.add_argument("--offset", type=int, default=0)
    parser.add_argument("--limit", type=int, default=8)
    parser.add_argument("--max-bytes", type=int, default=4096)
    parser.add_argument("--chars", type=int, default=160)
    args = parser.parse_args()
    try:
        data = json.loads(args.source.read_text(encoding="utf-8"), object_pairs_hook=unique_object,
                          parse_constant=reject_constant, parse_float=_DecimalToken)
        fields = [field.strip() for field in args.fields.split(",")]
        result = project(data, args.collection, fields, args.offset, args.limit,
                         args.max_bytes, args.chars, strict_fields=args.strict_fields)
    except (OSError, ValueError, RecursionError) as exc:
        # Do not echo source data or unbounded exception strings into the result.
        print("projection failed (" + type(exc).__name__ +
              "); check schema, fields, offset and byte budget", file=sys.stderr)
        return 2
    sys.stdout.buffer.write(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
