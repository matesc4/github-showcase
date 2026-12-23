[Deutsch](README.md) · **English** · [All examples](../index.html?lang=en)

# GGUF: Same tokenizer, different template?

Quantization variants may contain different accompanying metadata. This independent example compares tokenizer metadata and chat templates separately without loading a model. Results are reported only after the complete metadata section has been read.

![Matching tokenizer, different template](preview.svg)

[Try locally](index.html?lang=en) · Open the HTML file offline after extracting the portfolio. No installation needed for the interactive demo.

1. **Reordered fields:** both groups match despite the metadata order and fictional name changing.
2. **Changed template:** only the chat template differs.
3. **Reordered tokens:** only tokenizer metadata differs; array order matters.
4. **Missing template:** missing is neither empty nor equal.
5. **Cut file:** the comparison stops completely, even if relevant fields were already read.

## Implementation

The browser builds invented GGUF v3 metadata prefixes containing zero tensors. They contain made-up tokens and toy template strings which are never executed. The independently written reader follows the metadata type definitions in the [public GGUF specification](https://github.com/ggml-org/ggml/blob/master/docs/gguf.md).

* Group selection: `tokenizer.chat_template` and `tokenizer.chat_template.*` form the template group; any remaining `tokenizer.*` fields form the tokenizer group.
* Versioned display format `gguf-metadata-v1/fnv1a32`: standard 32-bit FNV-1a over the UTF-8 identifier (scheme, colon, group name, NUL), followed by complete GGUF entries sorted lexicographically by ASCII key (key length, key, type, typed value bytes). This is not a cryptographic or collision-resistant checksum. Direct byte equality, not the checksum, determines the comparison.
* Missing keys are listed separately. Two absent groups are never reported as a match.
* The reader caps each prefix at 32 MiB, metadata count at 4,096, keys at 255 bytes, individual strings at 16 MiB, total array elements at two million, and array depth at four. It checks 64-bit counts before conversion and rejects invalid UTF-8, duplicate keys, unknown types, invalid booleans and truncated values.

## Small command-line tool

With Node.js 22 or later, no additional packages:

~~~sh
node compare.mjs LEFT.gguf RIGHT.gguf
node --test test.mjs
~~~

The CLI reads at most 32 MiB from the start of each locally chosen regular file. It outputs only group status, checksums and differing or missing metadata keys, not values. Errors yield no partial comparison. Tests create tiny synthetic files, exercise the CLI entry point and simulate the offline interface in both languages.

## Scope

A bounded metadata reader for little-endian GGUF v2/v3 only. Big-endian data, full tensor and file validation, shards and larger prefixes are not covered. The comparison is between typed bytes, so semantically equivalent values encoded differently may differ. Unknown key semantics, fields outside the selected namespace, external templates and runtime settings are not interpreted. A match does not establish identical model weights, origin or runtime output and is not benchmark eligibility. No model is loaded.

