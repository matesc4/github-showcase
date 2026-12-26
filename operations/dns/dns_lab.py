"""Compare two failure signals over preconnected DNS-over-TCP test sockets."""

import socket
import struct
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
from dataclasses import dataclass
from time import perf_counter

# One A question for probe.test. The only accepted answer is 192.0.2.7.
QUESTION = b"\x05probe\x04test\x00" + struct.pack("!HH", 1, 1)
QUERY = struct.pack("!6H", 42, 0x0100, 1, 0, 0, 0) + QUESTION
ANSWER = (struct.pack("!6H", 42, 0x8180, 1, 1, 0, 0) + QUESTION
          + struct.pack("!HHHIH4B", 0xC00C, 1, 1, 0, 4, 192, 0, 2, 7))


@dataclass(frozen=True)
class Result:
    signal: str
    server: str
    elapsed_ms: float


def pair(stack):
    """Own both ends before exchanging any application data."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
        listener.bind(("127.0.0.1", 0))
        listener.listen(1)
        listener.settimeout(3)
        client = stack.enter_context(socket.socket(socket.AF_INET, socket.SOCK_STREAM))
        client.settimeout(3)
        client.connect(listener.getsockname())
        connection, peer = listener.accept()
        server = stack.enter_context(connection)
        if peer != client.getsockname():
            raise RuntimeError("Unexpected peer")
        server.settimeout(3)
        return client, server


def read_exact(sock, size):
    data = bytearray()
    while len(data) < size:
        chunk = sock.recv(size - len(data))
        if not chunk:
            raise EOFError("Peer closed the connection")
        data.extend(chunk)
    return bytes(data)


def exchange_check(sock, expected):
    frame = struct.pack("!H", len(expected)) + expected
    if read_exact(sock, len(frame)) != frame:
        raise ValueError("Unexpected DNS frame")


def send_frame(sock, payload):
    sock.sendall(struct.pack("!H", len(payload)) + payload)


def serve(primary, backup, mode):
    exchange_check(primary, QUERY)
    if mode == "healthy":
        send_frame(primary, ANSWER)
        return
    if mode == "stop":
        primary.close()
    # In silent mode the first socket stays open while we await the retry.
    exchange_check(backup, QUERY)
    send_frame(backup, ANSWER)


def measure(mode, timeout=1.0):
    if mode not in ("healthy", "silent", "stop") or not 0 < timeout <= 1:
        raise ValueError("Use healthy, silent or stop and a timeout in (0, 1]")
    with ThreadPoolExecutor(max_workers=1) as pool, ExitStack() as stack:
        first, primary = pair(stack)
        second, backup = pair(stack)
        worker = pool.submit(serve, primary, backup, mode)
        first.settimeout(timeout)
        start = perf_counter()
        send_frame(first, QUERY)
        try:
            exchange_check(first, ANSWER)
        except socket.timeout:
            signal = "timeout"
        except EOFError:
            signal = "EOF"
        else:
            signal = "answer"
        server = "primary"
        if signal != "answer":
            server = "backup"
            send_frame(second, QUERY)
            exchange_check(second, ANSWER)
        elapsed = (perf_counter() - start) * 1000
        worker.result()
        return Result(signal, server, elapsed)


if __name__ == "__main__":
    print("case     signal    answered by   elapsed (ms)")
    for case in ("healthy", "silent", "stop"):
        result = measure(case)
        print(f"{case:8} {result.signal:9} {result.server:12} {result.elapsed_ms:10.2f}")
