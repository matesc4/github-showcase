[Deutsch](README.md) · **English** · [All 13 examples](../README.md)

# Can two edits survive one save?

A and B both edit the same title from version 1. Choose who saves first, then compare the result with an unchecked write.

![Two drafts start at version 1. A saves Luna as version 2. B keeps Nova as an unsaved draft.](preview.svg)

## Try it offline

**[Download portfolio ZIP](https://github.com/matesc4/github-showcase/archive/refs/heads/main.zip)** · Extract the archive, open the top-level `index.html` and select **EN**. The demo runs offline. [Source](index.html)

1. **A then B** saves `Luna` as version 2. B still has `Nova` based on version 1.
2. **B then A** reverses the order. The first update wins again.
3. **Review together** shows one deliberate choice after reading version 2. Save `Luna + Nova` as version 3.
4. **Skip the check** lets the second writer silently replace the first edit.

## How it works

Each draft remembers the version it was based on. `writeIfCurrent` compares that version with the stored one. A mismatch keeps the proposal separate. A match updates the title and increments the version in the same step.

In [cas.py](cas.py), a single SQL update checks the version in its `WHERE` clause. A row count of zero signals a stale draft in this one-row example. The script runs both orders against temporary databases and removes them on exit. Drafts are held in memory during the run. There is no automatic merge or retry.

Run the optional SQLite example and its tests with Python 3.10 or later from this directory. The parallel test lets two threads read the same version before either can write.

~~~sh
python -B cas.py
python -B -m unittest -v test_cas
~~~

## Scope

The browser simulates ordered writes in memory. An optional Python example uses two SQLite connections. The version check works only when every writer follows the same rule.

## Tests

From this directory, run the tests with Node.js 20 or later. No packages to install.

~~~sh
node --test test.mjs
~~~

The JavaScript tests cover both writer orders, repeated stale attempts, an explicit merge and lost work when version checks are disabled. A small mock document exercises every case in both languages.
