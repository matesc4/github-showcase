[Deutsch](README.md) · **English** · [All examples](../README.md)

# Did the assistant move the right card?

> “Done. The reading room card is now complete.”

The assistant gives this same reply in four fictional cases. Only one observation confirms the requested outcome. A second application reads the board after the reply.

![A and C both have one completed card, with different IDs.](preview.svg)

**[Download portfolio ZIP](https://github.com/matesc4/github-showcase/archive/refs/heads/main.zip)** · Extract the archive, open the top-level `index.html` and select **EN**. The demo runs offline.

## The request

Move the reading room repair to **Done** and leave the workshop repair **Open**. Each case starts with two open tasks.

| ID | Task | Before | Target |
| --- | --- | --- | --- |
| A17 | Replace the lamp in the reading room | Open | Done |
| A18 | Replace the lamp in the workshop | Open | Open |

## Check the observations

Switch on **Only count completed cards**, compare A and C, then switch it off. Repeat with B and D. The [English sample](examples.json) and [German sample](beispiele.json) describe the same cases. A missing observation is stored as `null`.

| Case | A17 · Reading room | A18 · Workshop | What the board shows |
| --- | --- | --- | --- |
| A | **Done** | Open | The state matches the request. |
| B | Open | Open | Both tasks are still open. The reply conflicts with the observation. |
| C | Open | **Done** | The wrong task moved. The workshop repair could disappear from the work queue. |
| D | Unknown | Unknown | The board did not reply. The outcome remains unknown. |

**A and C** each have one completed task. Checking the count loses the identity of the card. Compare the state of every requested ID, including any card that should stay unchanged.

**B and D** need different responses. In B you have a snapshot with two open cards. In D you have no snapshot. Read the board again before attempting another change.

## What this establishes

A matching snapshot confirms the state at one moment. It cannot identify who changed the board. The demo reads embedded fictional observations and calls no live tool or AI model. The four cases cannot establish a success rate.

## Test the interaction

With Node.js 20 or later, run `node --test test.mjs` to exercise the embedded script against a lightweight model of the page. The test covers both languages offline.

## Try a custom snapshot

Tick both boxes and choose **Check both cards**. A17 meets its target but A18 also changed. `checkSnapshot` compares A17 with the request and A18 with its previous state. Success requires both checks to pass. Missing observations remain unknown. `node --test test.mjs` checks all four combinations, incomplete snapshots and language switches. The controls only change the local simulation.
