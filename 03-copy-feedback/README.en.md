[Deutsch](README.md) · **English** · [All examples](../README.md)

# How long should “Copied” stay?

Copy two colors in quick succession. Advance a virtual clock to see whether the first timer cuts the second confirmation short.

![The second copy starts at 1,500 ms. Its confirmation survives the first timeout at 2,000 ms and ends at 3,500 ms.](preview.svg)

## How it works

A successful copy starts a 2,000 ms confirmation. Each click gets a unique ID. Only the newest reply may show a confirmation. Earlier timeouts cannot clear a newer message. Closing the panel discards pending callbacks, clears the message and keeps the simulated clipboard value.

## Try it offline

**[Download portfolio ZIP](https://github.com/matesc4/github-showcase/archive/refs/heads/main.zip)** · Extract the archive, open the top-level `index.html` and select **EN**. The demo runs offline. [Source](index.html)

1. Choose **Two copies** to copy blue at 0 ms and teal at 1,500 ms. Select **+500 ms**. At 2,000 ms the comparison loses the message, while the protected timer keeps it.
2. Select **+1499 ms** and **+1 ms**. At 3,499 ms the second message is still visible. At 3,500 ms it disappears.
3. Choose **Reset**, then **Delayed blue** and **Copy teal**. Advance 500 ms. The old reply cannot replace teal. Repeat and close the panel before advancing to cancel all pending callbacks.

## Scope

Time advances only when you use a control. The clipboard and replies are simulated in memory. The demo never accesses the system clipboard or changes your files.

## Run the tests

From this folder with Node.js 20 or later, without additional packages

```sh
node test.mjs
```

The tests compare both timers at the exact boundary, deliver an older reply late, and close and reopen the panel with callbacks pending. The tests run the JavaScript embedded in the demo and check both languages with a small DOM stub.

**Asynchronous interfaces** · [01 Late replies](../01-late-responses/README.en.md) · [02 Saving while typing](../02-save-while-typing/README.en.md)
