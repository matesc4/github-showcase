[Deutsch](README.md) · **English** · [All examples](../README.md)

# Can you keep typing while saving?

Send “Alpha” and type “Beta” before the reply arrives. A generic “Saved” message could make you close the editor and lose your last edit.

![The editor sends Alpha, keeps Beta and receives a confirmation for Alpha only.](preview.svg)

## How it works

Every edit advances the revision counter, even when you type the original text again. Saving records a snapshot and request ID. A reply confirms that snapshot only. The protected editor tracks the highest confirmed revision separately and keeps the live draft intact.

## Try it offline

**[Download portfolio ZIP](https://github.com/matesc4/github-showcase/archive/refs/heads/main.zip)** · Extract the archive, open the top-level `index.html` and select **EN**. The demo runs offline. [Source](index.html)

1. Choose **Start over**. The first edit creates revision 1 with “Alpha”.
2. Select **Send** and then **Type Beta**. The confirmation is still pending.
3. Select **Confirm**. The first panel loses “Beta”. In the second, revision 1 is confirmed while “Beta” remains unsaved. Select **Save Beta** to see revision 2 confirmed.

## Scope

The example models one editor and a service that confirms revisions without rolling back newer ones. It does not resolve competing edits from different devices or persist data.

## Run the tests

From this folder with Node.js 20 or later, without additional packages

```sh
node test.mjs
```

Checks cover old and duplicate confirmations, out-of-order replies and identical text in distinct revisions. The tests run the JavaScript embedded in the demo and check both languages with a small DOM stub.

**Asynchronous interfaces** · [01 Late replies](../01-late-responses/README.en.md) · [03 Edge case · copy feedback](../03-copy-feedback/README.en.md)
