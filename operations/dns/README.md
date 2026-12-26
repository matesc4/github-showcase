# DNS fallback timing

[Deutsch](README.de.md)

A successful lookup can hide a one-second delay. To diagnose it, record what ended the first attempt and when the client received a valid answer from the backup.

## Earlier lab observation

In an isolated Linux lab with two dnsmasq instances in separate network namespaces, switching took about one second when the first service stayed silent and about one millisecond when it was stopped. All 12 silent-case retries succeeded. These figures describe that setup alone. This directory contains a simplified experiment. The original measurements and configuration are private.

## Run offline

From this directory with Python 3.10+ and its standard library:

```sh
python -B -m unittest -v
python -B dns_lab.py
```

The program opens two TCP connections to its own listeners on 127.0.0.1 using OS-assigned ephemeral ports. It sends a fixed DNS A query for `probe.test` and verifies the entire response, including the address `192.0.2.7`. It never calls the system resolver, changes DNS settings or requires administrator privileges.

## Read the result

One local run of this Python example on Windows with Python 3.13 yielded the following times.

| Case | First attempt | Answered by | Elapsed |
| --- | --- | --- | ---: |
| healthy | Valid response | Primary | 0.12 ms |
| silent | Read timed out after a configured 1 s | Backup | 1007.53 ms |
| stop | Peer closed the connection after reading the query (EOF) | Backup | 0.26 ms |

Timing starts just before the first send and ends after the client validates the answer. Both connections are ready before timing begins. The client tries the backup once on timeout or EOF. A wrong address fails validation. The tests use a shorter timeout for silence and check the actual signal instead of requiring a particular speed for EOF.

The close models a visible failure on an established connection. It does not reproduce stopping dnsmasq, UDP packet loss, connection setup or the retry policy of an operating system. The one-second wait is a client setting. To investigate a slow lookup, compare the primary and backup separately, then measure the complete lookup with the real client's retry policy.

AI assistance was used to prepare the example, tests and documentation.
