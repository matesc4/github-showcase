[Deutsch](README.md) · **English** · [All examples](../README.md)

# Can a late reply repaint the screen?

You open palette A, switch to B, then return to A. The latest request shows blue. A much older reply for A brings back red. Which color should stay?

![The late red reply replaces blue only when the view checks the palette name alone.](preview.svg)

## How it works

Two requests for A share a name but point to different snapshots. Both panels replay the same six events. The first accepts any reply matching the open palette. The second assigns a new ID on every visit and accepts only the active request. The pending map consumes each reply once.

## Try it offline

**[Download portfolio ZIP](https://github.com/matesc4/github-showcase/archive/refs/heads/main.zip)** · Extract the archive, open the top-level `index.html` and select **EN**. The demo runs offline. [Source](index.html)

Choose any of six reply orders. The ID check always accepts reply 3. The palette-only check ends on red whenever reply 1 arrives after reply 3.

### Default order 2 → 3 → 1

1. Choose **Start over** and step through A → B → A. Each visit gets a fresh ID.
2. At step 4, both views ignore the ochre reply for B. At step 5 both show blue for A.
3. At step 6, the palette-only check turns red. The request check keeps blue because reply 1 cannot update request 3.

## Scope

This deterministic replay models one view. It ignores stale replies without cancelling network requests or managing a cache.

## Run the tests

From this folder with Node.js 20 or later, without additional packages

```sh
node test.mjs
```

Checks include unknown IDs, repeated replies, rapid revisits and the final color. The tests run the JavaScript embedded in the demo and check both languages with a small DOM stub.

**Asynchronous interfaces** · [02 Saving while typing](../02-save-while-typing/README.en.md) · [03 Edge case · copy feedback](../03-copy-feedback/README.en.md)
