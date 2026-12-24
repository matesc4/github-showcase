"""One local process-failure experiment. Every channel is created by this run."""
import argparse
import json
import multiprocessing as mp
import socket
import time
from contextlib import ExitStack

from measure import (
    ATTEMPTS, BASELINE, PERIOD_NS, PROBE_TIMEOUT_MS, ROUTER_TIMEOUT_MS, assess,
)


def read_frame(channel, size):
    data = b""
    while len(data) < size:
        part = channel.recv(size - len(data))
        if not part:
            raise EOFError
        data += part
    return data


def backend(channel, identity):
    with channel:
        channel.settimeout(8)
        try:
            for _ in range(ATTEMPTS + 1):
                request = read_frame(channel, 1)
                channel.sendall(identity + request)
        except (EOFError, OSError):
            return


def router(client, primary, standby):
    # The router knows only its two upstream sockets. No control/injection channel.
    with client, primary, standby:
        client.settimeout(8)
        for channel in (primary, standby):
            channel.settimeout(ROUTER_TIMEOUT_MS / 1000)
        active = primary
        try:
            for _ in range(ATTEMPTS):
                request = read_frame(client, 1)
                try:
                    active.sendall(request)
                    reply = read_frame(active, 2)
                    expected = b"A" if active is primary else b"B"
                    if reply != expected + request:
                        client.sendall(b"?" + request)
                        return
                except (EOFError, OSError):
                    # The affected request fails visibly; no hidden retry.
                    reply = b"!" + request
                    active = standby
                client.sendall(reply)
        except (EOFError, OSError):
            return


def probe(channel, results, origin):
    # This worker has no backend handle, route selector or fault notification.
    with channel, results:
        channel.settimeout(PROBE_TIMEOUT_MS / 1000)
        scheduled = time.monotonic_ns()
        for seq in range(ATTEMPTS):
            remaining = scheduled - time.monotonic_ns()
            if remaining > 0:
                time.sleep(remaining / 1e9)
            start = time.monotonic_ns()
            request = bytes([seq])
            identity = None
            try:
                channel.sendall(request)
                reply = read_frame(channel, 2)
                if reply == b"!" + request:
                    status = "upstream_error"
                elif reply in (b"A" + request, b"B" + request):
                    status = "ok"
                    identity = "primary" if reply[:1] == b"A" else "standby"
                else:
                    status = "invalid_response"
            except TimeoutError:
                status = "timeout"
            except (OSError, EOFError):
                status = "channel_error"
            end = time.monotonic_ns()
            results.send(dict(seq=seq, start_ns=start-origin, end_ns=end-origin,
                              status=status, backend=identity))
            # Keep the cadence, without generating a burst of catch-up samples.
            scheduled = max(scheduled + PERIOD_NS, end)


def execute():
    ctx = mp.get_context("spawn")
    origin = time.monotonic_ns()
    processes = {}
    samples = []
    events = {}
    report = {"schema": 1, "experiment": "local-process-failover", "passed": False,
              "clock": "monotonic_ns_relative_to_start", "events": events, "samples": samples}

    def launch(role, target, args):
        process = ctx.Process(target=target, args=args, name=role)
        process.start()
        processes[role] = process
        return process

    try:
        with ExitStack() as stack:
            def pair():
                ends = socket.socketpair()
                for channel in ends:
                    stack.enter_context(channel)
                return ends

            primary_side, primary_app = pair()
            standby_side, standby_app = pair()
            entry, client = pair()
            receiver, sender = ctx.Pipe(duplex=False)
            stack.enter_context(receiver)
            stack.enter_context(sender)
            primary = launch("primary", backend, (primary_app, b"A"))
            primary_app.close()
            launch("standby", backend, (standby_app, b"B"))
            standby_app.close()
            for channel, identity in ((primary_side, b"A"), (standby_side, b"B")):
                channel.settimeout(4)
                channel.sendall(b"~")
                if read_frame(channel, 2) != identity + b"~":
                    raise ValueError("backend_preflight_failed")
            events["both_backends_verified_ns"] = time.monotonic_ns() - origin
            launch("router", router, (entry, primary_side, standby_side))
            for channel in (entry, primary_side, standby_side):
                channel.close()
            launch("probe", probe, (client, sender, origin))
            client.close()
            sender.close()
            deadline = time.monotonic() + 8
            while len(samples) < ATTEMPTS:
                remaining = deadline - time.monotonic()
                if remaining <= 0 or not receiver.poll(remaining):
                    raise ValueError("probe_deadline")
                samples.append(receiver.recv())
                if len(samples) == BASELINE:
                    if not primary.is_alive() or not all(
                        row["status"] == "ok" and row["backend"] == "primary" for row in samples
                    ):
                        raise ValueError("unsafe_or_unready_fault_target")
                    events["injection_ns"] = time.monotonic_ns() - origin
                    primary.terminate()
                    primary.join(1)
                    if primary.exitcode in (None, 0):
                        raise ValueError("fault_exit_unconfirmed")
                    events["primary_exit_confirmed_ns"] = time.monotonic_ns() - origin
            report["metrics"] = assess(samples, events["injection_ns"],
                                       events["primary_exit_confirmed_ns"])
            for role in ("probe", "router", "standby"):
                processes[role].join(1)
                if processes[role].exitcode != 0:
                    raise ValueError("worker_did_not_finish_" + role)
        report["passed"] = True
    except ValueError as exc:
        report["error"] = str(exc)
    except (OSError, EOFError, KeyboardInterrupt) as exc:
        report["error"] = type(exc).__name__
    finally:
        exit_codes = {}
        for role, process in reversed(processes.items()):
            if process.is_alive():
                process.terminate()
                process.join(1)
            if process.is_alive():
                process.kill()
                process.join(1)
            exit_codes[role] = process.exitcode
            if process.exitcode is not None:
                process.close()
        report["cleanup"] = {"all_started_processes_exited": None not in exit_codes.values(),
                             "exit_codes": exit_codes}
        report["passed"] = (report["passed"] and "error" not in report
                            and report["cleanup"]["all_started_processes_exited"])
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", required=True,
                        help="start four short-lived local processes")
    parser.parse_args()
    output = execute()
    print(json.dumps(output, indent=2))
    raise SystemExit(0 if output["passed"] else 1)
