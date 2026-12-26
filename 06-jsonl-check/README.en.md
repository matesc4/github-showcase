[Deutsch](README.md) · **English** · [All examples](../README.md)

# Which lines can you keep?

A broken record can interrupt an entire import. Inspect each line on its own and see exactly where the next usable record starts.

![Four JSON records. Lines 1 and 4 pass. Line 2 has invalid syntax and line 3 repeats a key.](preview.svg)

## Try it offline

**[Download portfolio ZIP](https://github.com/matesc4/github-showcase/archive/refs/heads/main.zip)** · Extract the archive, open the top-level `index.html` and select **EN**. The demo runs offline. [Source](index.html)

1. **Mixed records** accepts lines 1 and 4. Line 2 has invalid syntax. Line 3 gives two values for the same key.
2. **Unicode separators** keeps two separators inside a string. Both records pass.
3. **Byte limit** skips a 34-byte line and continues with line 3.
4. **Nested objects** compares independent keys with an equivalent escaped key inside the same object.

## How it works

`checkLines` splits on LF, excludes the CR in CRLF and ignores a single empty segment after the final LF. A blank record between two lines fails. Each line may contain any JSON value. The full input is capped at 4,096 UTF-8 bytes and a record at 32 bytes, excluding its line ending.

After `JSON.parse` confirms the grammar, `hasDuplicate` scans the original text. It decodes each key and tracks one set per object. A duplicate is rejected by this example even if the parser would accept it. The report contains only line numbers, byte counts and status codes. The page displays the synthetic input alongside it.

## Scope

The demo checks small, already decoded JavaScript strings. It reports syntax and key collisions, without checking a schema or validating the original file encoding.

## Tests

From this directory, run the tests with Node.js 20 or later. No packages to install.

~~~sh
node --test test.mjs
~~~

Tests cover incomplete records, escaped quotes, nested objects, blank lines, Unicode separators, exact byte limits and a missing final LF. A small mock document exercises every case in both languages.

## Streaming log checks

[check_log.py](check_log.py) reads a file or standard input (`-`) with Python 3.10+. The [example log](sample.jsonl) contains two deliberate errors.

~~~sh
python -B check_log.py sample.jsonl
python -B -m unittest -v
~~~

Each issue reports a one-based line number and one-based UTF-8 byte position within the line. `duplicate` marks the opening quote of the repeated key. Other codes are `syntax`, `utf8`, `long` and `depth`. At nesting level 129 the CLI identifies the opening bracket. Only an earlier runtime recursion limit leaves the position unknown (`null`). Output omits record contents. The final row summarizes the run, here `{"lines":5,"valid":3,"invalid":2}`.

The default `--max-bytes` is 65,536 per line, with a range of 1 to 1,048,576 excluding LF or CRLF. Oversized lines are discarded in bounded chunks. Exit codes are 0 for success, 1 for invalid lines and 2 for invocation or I/O errors. No schema validation is performed.
