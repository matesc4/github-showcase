"""In-cluster policy check, also used to verify the loopback advertisement."""
import http.client
import ipaddress
import os
import socket
import sys


def denied(address):
    # A timeout after TCP connect, an HTTP error or a DNS failure cannot pass.
    for _ in range(2):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as conn:
            conn.settimeout(2)
            try:
                conn.connect((address, 8080))
            except TimeoutError:
                continue
            raise RuntimeError("Unexpected TCP connection")


def advertised(address, oid, port=8080):
    conn = http.client.HTTPConnection(address, port, timeout=6)
    try:
        conn.request("GET", "/state.git/info/refs?service=git-upload-pack")
        response = conn.getresponse()
        data = response.read(4096)
        if (response.status != 200 or
                response.getheader("Content-Type") != "application/x-git-upload-pack-advertisement"
                or not data.startswith(b"001e# service=git-upload-pack\n0000")
                or oid.encode() + b" refs/heads/main" not in data):
            raise RuntimeError("Wrong Git advertisement")
    finally:
        conn.close()


if __name__ == "__main__":
    if (os.name != "posix" or os.geteuid() != 10001 or sys.argv[0] != "-c" or len(sys.argv) != 4):
        raise SystemExit("Internal lab Pod entry point only")
    host, revision, expected = sys.argv[1:]
    if not any(ipaddress.IPv4Address(host) in ipaddress.ip_network(net) for net in
               ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16")):
        raise SystemExit("Private IPv4 Service IP required")
    if expected == "deny":
        denied(host)
    elif expected == "allow":
        advertised(host, revision)
    else:
        raise SystemExit(1)
