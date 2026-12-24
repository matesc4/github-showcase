# Failover after an application process exits

[Deutsch](README.md) · English · [Incident triage](../README.en.md) · [Explore all ten runs](https://matesc4.github.io/github-showcase/11-incident-triage/labs/index.html?lang=en#failover)

How long does it take a client to observe a valid response after the active process exits? This experiment measures the switch between two real, stateless Python processes. An independent client keeps probing the same local entry point while the supervisor terminates the active process.

**Measured on one host** · Five runs on [Windows](evidence/failover-windows.json) with Python 3.13.14 and five on [Ubuntu in WSL](evidence/failover-linux.json) with Python 3.14.4 each recorded six successful requests followed by one error. The first valid standby response arrived 96.308 to 99.272 ms after confirmed exit. This includes the wait for the next probe. The 320 requests cannot establish host availability.

| Role | Observable behavior |
|---|---|
| Primary and standby services | Each echoes a request's sequence number with its own identity. Both must respond before injection. |
| Router | Initially forwards to the primary. On a connection failure, it reports the affected request as failed and switches to the standby for the next request. |
| Probe | Sends 32 sequentially numbered requests at a target interval of 50 ms without retries. It has no access to the backends or supervisor control path. |
| Supervisor | After six verified primary responses, terminates only its own primary child. It timestamps the termination request and the confirmed exit separately. |

## Reproduce the experiment

From the directory containing this README, use Python 3.13 (standard library). The offline tests use synthetic timestamp fixtures.

```console
python -B -m unittest discover -p "test_*.py" -v
```

The following commands start real local processes. The first runs the experiment. The second checks two failure paths. A supervisor-side preflight read error must leave both started services stopped. In a separate full run, the supervisor simulates a cleanup error after all channels close. It must mark the run as failed even when all four processes have exited. The result of that check appears under `late_error`.

```console
python -B run.py --live
python -B check_cleanup.py --live
```

Each live command writes one JSON document to stdout. Exit code 0 means that its check passed. To compare runs, save each output in a separate file outside the source directory. A future CI job should run at least three independent repetitions and retain failed runs as well.

## Read the evidence

Timestamps in `samples` and `events` are nanoseconds since the same monotonic start. Each request records its start, end, status and verified service identity. Failed requests carry no identity. The `metrics` object records the sample count, observed errors, probe timeouts, scheduled interval, both timeouts and the largest gap between request starts. The router allows 100 ms per socket operation on its upstream exchange. The client allows 200 ms per socket operation at the entry point.

- `first_standby_after_confirmed_exit_ms` measures from confirmed exit to the end of the first successful standby request that started thereafter.
- `three_standby_after_confirmed_exit_ms` ends at the third consecutive valid standby response. The final three requests must also succeed on the standby.
- Requests in flight when exit is confirmed stay in the trace and are excluded from both recovery measurements. Any gap exceeding 250 ms between request starts, incorrect payload, or unconfirmed process exit fails the run.
- `cleanup.exit_codes` records the observed exit code for each started process. Following successful injection, the primary has a nonzero exit code while the router, probe and standby exit normally with zero.

## Scope and limitations

Four short-lived child processes on one host share only preconnected local socket pairs and a private results channel. There is no configurable destination, long-lived listener, credential, or package installation. On failure, the supervisor cleans up by its own process handles. This tests one process failure with the host and router still running. It does not test node or router failure, data durability, or production availability. An interruption may fit entirely between samples. Reported time includes the wait until the next probe.

**Interview question:** Why measure from confirmed exit? Requesting termination and observing process exit are distinct operating-system events. The trace retains both events and each request boundary so a reader can reproduce the calculation.
