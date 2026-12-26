**English** · [Deutsch](README.md) · [Gallery](https://matesc4.github.io/github-showcase/?lang=en#labs)

# Can this job be called complete?

[Open the demo in your browser](https://matesc4.github.io/github-showcase/13-evidence-recovery/index.html?lang=en)

To run the demo offline, extract the portfolio and open `13-evidence-recovery/index.html` in your browser.

Three fictional text files are processed by a simple worker. Each expected result is written into the fixture in advance; it is not inferred from the worker's report. A saved progress hint and a current output are different kinds of evidence.

## Try it

1. The demo starts interrupted after A.txt; B.txt and C.txt are missing.
2. Select **Claim done**. The report now says Done but the independent check remains 1 of 3.
3. Select **Resume & check**. The toy worker rebuilds B.txt and C.txt; it does not rewrite matching A.txt.
4. Select **Revise B**. B.txt now has a new source revision. The saved progress hint still says 3 of 3, but only two outputs match.
5. Resume, then try **Remove output C** or **Corrupt output A**. The check independently identifies missing evidence or a wrong result.
6. Resume again. The check is complete; another resume performs no writes.

The expected state is deliberately transparent. The worker trims whitespace and uppercases input text. The verifier checks the result and revision against the manually specified fixture. It does not interpret a worker's self-report as success.

## Test

From the repository root, using Node.js 22 or later:

```sh
node --test 13-evidence-recovery/test.mjs
```

The tests execute the same browser scripts in Node with a lightweight DOM model, including interruption, false claims, missing output, stale revision, wrong result, selective resume, idempotency and both language controls.

## Scope

All inputs and outputs are invented and kept in memory for the duration of the page. A revision label is not a cryptographic proof. The toy verifier knows the expected results, and demonstrates the general distinction between a progress hint, a completion claim and independent evidence. It does not read or write local files, persist a checkpoint after browser reload, connect to a real service, verify an agent, handle concurrent writers, or provide a production recovery system.

The source is original for this demonstration, following simple general verification principles. See the [repository license](../LICENSE).

## Recovery in a new process

`node --test test.mjs` starts the [test worker](restart-worker.mjs) in a temporary directory. After writing A and checkpoint 1, the worker deliberately exits with code 75. A new process reads the files, reuses A and writes B and C. Despite checkpoint 3, a further restart detects corrupted A, stale B and missing C. After repair, the next run leaves all output files untouched.

The browser demo stays in memory. The test shares its verification logic and does not simulate power loss or partial file writes.

## Related lab

[What if a model comparison stops after 101 replies?](https://github.com/matesc4/github-showcase/blob/main/operations/benchmark/README.md) The companion SQLite exercise checks the original data and fills only missing rows.
