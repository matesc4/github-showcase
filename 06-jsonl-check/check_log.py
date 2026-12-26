"""Stream JSON Lines from a local file or stdin. No record contents in reports."""
import argparse
import json
from pathlib import Path
import sys


def key_issue(line):
    """Scan validated JSON, skipping whole strings, with one key set per object."""
    decoder = json.JSONDecoder()
    scopes = []
    at = 0
    while at < len(line):
        char = line[at]
        if char == '"':
            start = at
            value, at = decoder.raw_decode(line, at)
            while at < len(line) and line[at] in " \r\t":
                at += 1
            if line[at:at+1] == ":":
                if value in scopes[-1]:
                    return "duplicate", start
                scopes[-1].add(value)
            continue
        if char == "{":
            scopes.append(set())
        elif char == "}":
            scopes.pop()
        elif line.startswith(("NaN", "Infinity", "-Infinity"), at):
            # The Python decoder accepts these extensions by default.
            return "syntax", at
        at += 1
    return None


MAX_DEPTH = 128


def depth_offset(line):
    """Bound nesting before decoding, independently of platform stack size."""
    depth = 0
    quoted = escaped = False
    for i, char in enumerate(line):
        if escaped:
            escaped = False
        elif quoted and char == "\\":
            escaped = True
        elif char == '"':
            quoted = not quoted
        elif not quoted:
            if char in "[{":
                depth += 1
                if depth > MAX_DEPTH:
                    return i
            elif char in "]}":
                depth -= 1
    return None


def inspect(raw):
    try:
        line = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        return "utf8", exc.start + 1
    excessive = depth_offset(line)
    if excessive is not None:
        return "depth", len(line[:excessive].encode("utf-8")) + 1
    try:
        # Validate grammar without converting arbitrarily large numeric fields.
        json.loads(line, parse_int=str, parse_float=str)
    except json.JSONDecodeError as exc:
        issue = "syntax", exc.pos
    except RecursionError:
        # No exact parser position is exposed at the recursion limit.
        return "depth", None
    else:
        issue = key_issue(line)
        if issue is None:
            return None
    code, offset = issue
    return code, len(line[:offset].encode("utf-8")) + 1


def scan(stream, max_bytes):
    """Read one bounded chunk at a time, even without line terminators."""
    totals = dict(lines=0, valid=0, invalid=0)
    while raw := stream.readline(max_bytes + 2):
        totals["lines"] += 1
        if raw.endswith(b"\n"):
            raw = raw[:-1].removesuffix(b"\r")
        elif len(raw) > max_bytes:
            while chunk := stream.readline(max_bytes + 2):
                if chunk.endswith(b"\n"):
                    break
        issue = ("long", max_bytes + 1) if len(raw) > max_bytes else inspect(raw)
        if issue:
            code, byte = issue
            totals["invalid"] += 1
            yield dict(line=totals["lines"], byte=byte, error=code)
        else:
            totals["valid"] += 1
    yield totals


def report(stream, limit):
    for row in scan(stream, limit):
        print(json.dumps(row, separators=(",", ":")))
    return int(row["invalid"] > 0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", nargs="?", default="-", help="JSONL file / JSONL-Datei (default: stdin)")
    parser.add_argument("--max-bytes", type=int, default=65536, help="bytes per line / Byte je Zeile")
    args = parser.parse_args()
    if not 1 <= args.max_bytes <= 1048576:
        parser.error("--max-bytes: 1–1048576")
    try:
        if args.file == "-":
            return report(sys.stdin.buffer, args.max_bytes)
        with Path(args.file).open("rb") as stream:
            return report(stream, args.max_bytes)
    except OSError:
        print("I/O error / Ein- oder Ausgabefehler", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
