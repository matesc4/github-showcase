[Deutsch](README.md) · **English** · [All examples](../README.md)

# Find Café without typing the accent

Two entries have the same title. Find one by combining plain text with its row number. Try “cafe #7” and then remove the number to see what changes.

![The query cafe #7 finds Café Luma in row 7 and excludes the identical title in row 70.](preview.svg)

Select a hit to jump to its line in the fictional import log. `cafe #7` and `cafe #70` lead to separate entries with the same name. Only the comparison text is normalized.

## How it works

Text is lowercased, decomposed with Unicode NFD and stripped of combining marks. Both `ß` and `ẞ` become `ss`. Space-separated terms use AND logic and can occur in any order as substrings of the title. A token beginning with `#` must match the complete row ID. Thus `#07`, `#7x` and `#` do not match `#7`. Empty input shows all rows. User input stays in the input field and is never interpreted as markup or a regular expression.

## Try it offline

**[Download portfolio ZIP](https://github.com/matesc4/github-showcase/archive/refs/heads/main.zip)** · Extract the archive, open the top-level `index.html` and select **EN**. The demo runs offline. [Source](index.html)

1. Try `cafe #7`. Only `#7 Café Luma` matches. `#70` has the right title but the wrong number.
2. Select `luma cafe` to see both entries in spite of reversed word order. Select `strasse` to find `Straße Lima`.
3. Type `buHne` to find `Bühne Sol`. Try `[` or `<b>` to see a literal search. Choose **Clear** to show every row.

## Scope

This is a simple filter for Latin-script examples. It has no spell correction, stemming or language-specific sorting. “ü” matches “u” but not “ue”. Original labels remain unchanged.

## Run the tests

From this folder with Node.js 20 or later, without additional packages

```sh
node test.mjs
```

The tests cover composed and decomposed accents, mixed case, ß, exact IDs, punctuation, empty input and markup-like strings. The tests run the JavaScript embedded in the demo and check both languages with a small DOM stub.
