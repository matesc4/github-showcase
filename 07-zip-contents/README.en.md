[Deutsch](README.md) · **English** · [All examples](../README.md)

# Is this the ZIP you meant to share?

An archive can pass its checksum tests and still contain a changed file. Compare the names and bytes with a separate reference.

![A readable ZIP with correct checksums contains 441 in tone.txt where 440 was expected.](preview.svg)

## Try it offline

**[Download portfolio ZIP](https://github.com/matesc4/github-showcase/archive/refs/heads/main.zip)** · Extract the archive, open the top-level `index.html` and select **EN**. The demo runs offline. [Source](index.html)

1. **Extra file** finds `tmp.txt` alongside the two expected entries.
2. **Changed bytes** finds `441` instead of `440` in `tone.txt`. The two strings have the same size.
3. **Missing file** and **Duplicate name** show why checking only the files you happen to encounter is insufficient.
4. **Exact match** accepts exactly one `dot.txt` containing `dot` and one `tone.txt` containing `440`.

## How it works

`sampleZip` decodes one of five embedded ZIP files. `storedEntries` checks the central directory against local records and recomputes CRC-32 for each payload in memory. `compareZip` checks every name, byte and occurrence against two fixed reference entries. The reference lives outside the archives.

The reader expects consecutive local records in directory order, plain ASCII filenames, no compression, no options, no comments, at most eight entries and at most 4,096 bytes. Its scope is the content of these examples. Authenticity and arbitrary ZIP layouts are outside this scope.

## Scope

Five tiny synthetic ZIP archives are embedded in this page. The reader accepts only their simple uncompressed layout. It never writes files to disk.

## Tests

From this directory, run the tests with Node.js 20 or later. No packages to install.

~~~sh
node --test test.mjs
~~~

Tests cover all five comparisons, a known CRC-32 value, a byte changed without updating its CRC, and several damaged headers. A small mock document exercises every case in both languages.

## Release check in CI

In the [CI workflow](../.github/workflows/ci.yml), [release.py](release.py) builds a temporary compressed ZIP with this standalone HTML demo, both previews and the license. Only after closing the archive does the checker read the separate [reference list](release-manifest.json). It compares names, counts and decompressed bytes against the checked-out files. Four negative cases produce readable archives with valid CRCs and one packaging error each. The archive stays local and is removed afterwards.

~~~sh
python -B release.py
python -B -m unittest -v
~~~

This detects packaging errors. It does not authenticate the repository or verify a signature.
