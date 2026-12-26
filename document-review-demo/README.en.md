[Deutsch](README.md) · **English** · [All examples](../README.md)

# Reviewing conflicting statements in a report

## Incident report · INC-042

The fictional report gives 09:14:00 UTC as the first successful external request after the restart. Which source can support that claim?

| UTC | Source | Observation |
|---|---|---|
| 09:14:00 | Process log | Restart complete |
| 09:14:06 | External probe | `GET /catalog` returned HTTP 503 |
| 09:14:16 | External probe | `GET /catalog` returned HTTP 200 |

With synchronized clocks and a complete probe log, the first successful **external request at 09:14:16 UTC** settles the claim. The process log only confirms the restart. The exact recovery time between probes remains unknown. In the [demo](index.html?lang=en) you can check the source and undo the correction.

## Second case · Materials report

The report *New lighting in the reading room* is ready for review. The item amounts add up correctly. Is it ready to send?

**[Download portfolio ZIP](https://github.com/matesc4/github-showcase/archive/refs/heads/main.zip)** · Extract the archive, open the top-level `index.html` and select **EN**. The demo runs offline.

## Project report · June 2026

> **Summary**  
> All six reading desks now have lighting. Installation is complete. Total material costs for the project came to **€1,480.00**.

The **approved materials list** is the reference for this review.

| Item | Amount |
| --- | ---: |
| 6 reading lights | €960.00 |
| 2 lighting tracks | €580.00 |
| 6 mounting kits | €300.00 |
| **Total materials** | **€1,840.00** |

Choose the summary, the materials list or no change. Compare both passages and open the revised report. Return to the original to try another answer.

<details>
<summary>Show the calculation and correction</summary>

![The summary is 360 euros below the approved list.](preview.svg)

The three items total €960 + €580 + €300 = **€1,840**. Both passages describe all materials for the same project. The summary is **€360 too low**.

Change only the summary from **€1,480.00** to **€1,840.00**. The approved list is the reference. Without an agreed source, you could flag the inconsistency but would first need to establish the correct amount.

</details>

## What this demonstrates

A useful finding points to both passages, quantifies the difference and justifies the smallest possible edit. The page calculates the totals in cents and switches between prepared views. All amounts and text are fictional. It performs no automatic document review, runs no AI model and sends no data.

## Test the interaction

With Node.js 20 or later, run `node --test test.mjs` to exercise the embedded script against a lightweight model of the page. The test covers both languages offline.
