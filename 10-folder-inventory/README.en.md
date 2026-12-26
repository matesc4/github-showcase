[Deutsch](README.md) · **English** · [All examples](../README.md)

# When is a file count complete?

A link points back to the starting folder. Try a simulated Windows directory tree, then see how an access error or a hard limit changes the result.

![Two files total twelve bytes. A link from Sub back to Lab is skipped to avoid revisiting the root.](preview.svg)

## Try it offline

**[Download portfolio ZIP](https://github.com/matesc4/github-showcase/archive/refs/heads/main.zip)** · Extract the archive, open the top-level `index.html` and select **EN**. The demo runs offline. [Source](index.html)

1. **Back link** counts two files and twelve bytes. One link is skipped.
2. **Access denied** counts one file and five bytes. The unreadable branch makes the result incomplete.
3. **Five files, limit 2** stops inside a single folder after two entries.
4. **Two files, limit 2** uses the entire budget. No entry remains, so this count is complete.

## How it works

The browser walks the tree depth first. Its stack stores a cursor per open folder. Every child consumes one visit, including a directory or a skipped link. The root is excluded. The limit applies before processing each child and may range from 0 to 500. A full budget alone does not establish that work was missed.

The optional [inventory.py](inventory.py) demonstration uses Python 3.10 or later and visits a temporary tree breadth first with `os.scandir`. Its five equal-sized files make the result independent of enumeration order. The iterator can look one entry ahead to detect remaining work. The example expects a stationary tree. It counts file entries, including separate hard-link names, and does not establish a filesystem snapshot.

~~~sh
python -B inventory.py
python -B -m unittest -v test_inventory
~~~

The Python example returns two files and eight bytes at limit 2, then five files and twenty bytes at limit 5. The tests simulate an access error and Windows reparse attributes without changing permissions.

On Linux, [test_inventory.py](test_inventory.py) also creates a real `Sub/Back → ..` symlink in a temporary directory. At limit 4 the test counts two files totaling twelve bytes and one folder. The link accounts for one more visit. Its relative path appears in `skipped_paths` and the walk never follows it. At limit 3 work remains. Other platforms skip this Linux test.

## Scope

The browser walks synthetic entries only. Links and Windows reparse points are excluded from the count. An unreadable branch or unvisited entry makes the result incomplete.

## Tests

From this directory, run the tests with Node.js 20 or later. No packages to install.

~~~sh
node --test test.mjs
~~~

Tests cover skipped link targets, inaccessible folders, an internal budget stop, the exact limit, empty input and invalid limits. A small mock document exercises every case in both languages.
