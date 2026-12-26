# Resuming a model comparison after 101 responses

[Deutsch](README.de.md)

**Should the runner request response 102?** Only if the 101 saved responses still match the checkpoint. Recreating a lost response could hide a data loss, even if the final count looks right.

## What happened in practice

In a personal model comparison, a failure while recording tool results interrupted a run. After the fix, the same run reached 160 unique responses across four models, including 40 warm-ups. All 101 original checksums matched the final records. These counts describe coverage. Answer accuracy requires a separate evaluation.

## Try the synthetic example

This AI-assisted implementation, its tests and documentation recreate the recovery decision with invented responses and timings. Only the aggregate counts come from the case. No private records, model, network connection or installation of dependencies are required. Run here with Python 3.10+ and its standard library.

```sh
python -B recovery.py
python -B -m unittest
```

```text
Synthetic run | checkpoint 101/160
Added 59 | retry added 0 | unchanged 101
Verified 160/160 | synthetic latency excludes warm-ups
Model   Warm-ups   Measured   Median (ms)
A             10         30          82.0
B             10         30          92.0
C             10         30         102.0
D             10         30         112.0
```

The example assigns each model 10 warm-ups and 30 measured trials. Warm-ups have an extra 300 ms by design. Only the 30 measured values enter each median. These numbers illustrate filtering and cannot rank real models.

## Exercise the stop conditions

Run each command separately. Each starts a fresh in-memory SQLite database and exits with code 1 before appending anything.

| Command | Reason to stop |
| --- | --- |
| `python -B recovery.py --fault changed` | A timing changed even though the row count stayed the same. |
| `python -B recovery.py --fault missing` | An original response disappeared. |
| `python -B recovery.py --fault unexpected` | An unplanned model appeared in the results. |

## How the check works

1. Save a SHA-256 digest of each compact JSON array containing model, trial, phase, reply and elapsed milliseconds. Keep this snapshot separate from the table.
2. Start a write transaction. Check the original keys and digests, then compare the stored keys with the plan. A composite primary key prevents duplicate trials.
3. Insert only missing planned keys. Check the entire run before committing. A test deliberately corrupts a new row during insertion and verifies that the whole batch rolls back.

The example simulates an interruption within one process. It assumes a trusted snapshot and can regenerate later synthetic rows for comparison. A real restart needs durable storage and a separately protected snapshot. Real model responses may differ on replay.

Related exercises include [recovering file-based evidence](../../13-evidence-recovery/README.en.md) and [benchmark quality and telemetry](https://github.com/matesc4/benchmark-quality-telemetry).

## Optional local web view and CSV

In a virtual environment, install the two optional packages once. The CLI and report tests still work without them.

```sh
python -m pip install fastapi uvicorn
python -B web.py
```

Open [the English report](http://127.0.0.1:8000/) or [the German report](http://127.0.0.1:8000/de). The language link at the top switches views. Both use the same CSV. Select **Download all 160 rows (CSV)** in English. The server listens only on the loopback address. It builds a fresh example in memory at startup and uses no external services or user files. Stop it with Ctrl+C.

The CSV includes every trial. Filter `phase` to `measure` to reproduce the medians, or group by `source` to distinguish the 101 checkpoint rows from the 59 resumed rows. The route test runs automatically when FastAPI is present. Tested with Python 3.13, FastAPI 0.168.5 and Uvicorn 0.58.0.
