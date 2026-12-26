[Deutsch](README.md) · **English** · [All examples](../README.md)

# Can you read all three fields?

One byte can decide whether a field is complete. Compare four versions of the same tiny binary header, without loading a model.

![The header lists three fields. Orbit needs five bytes, but only four remain.](preview.svg)

## Try it offline

**[Download portfolio ZIP](https://github.com/matesc4/github-showcase/archive/refs/heads/main.zip)** · Extract the archive, open the top-level `index.html` and select **EN**. The demo runs offline. [Source](index.html)

1. **Remove one byte** leaves two complete fields. The last text field declares five bytes for `Orbit` but ends after `Orbi`.
2. **Restore the byte** puts back `74` in hexadecimal. All three fields can now be read.
3. **Inflate the length** changes one byte of the length prefix. The reader rejects the request before reading the value.
4. **Invalid UTF-8** replaces the i in Orbit with `FF`. Offsets start at zero. Truncation marks the first missing byte. An excessive length shows both the field start and the modified byte.

[Continue to the GGUF comparator with CLI and strict mode](../12-gguf-comparator/README.en.md)

## How it works

`fixtureGGUF` builds an in-memory header followed by three metadata entries. `inspectGGUF` checks the magic bytes, version, counts and each length before advancing a cursor. Unsigned 64-bit lengths stay as integers of type `BigInt` until the bounds check passes.

The example accepts at most 4,096 bytes and eight entries. Each entry must have a unique 1–64 byte key using letters A–Z or a–z, digits, dots or underscores, and a UTF-8 string value (type 8) of at most 128 bytes. Arrays, other value types, tensor data and trailing bytes are outside this subset.

## Scope

This reader handles a small subset of little-endian GGUF v3 with zero tensors. Reading a header says nothing about whether a model runs.

## Tests

From this directory, run the tests with Node.js 20 or later. No packages to install.

~~~sh
node --test test.mjs
~~~

Tests cover every truncation point, invalid headers, bounds, unsupported types, malformed UTF-8 and a view starting at a nonzero offset. A small mock document exercises every case in both languages.
