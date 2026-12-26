import unittest
from contextlib import ExitStack

from dns_lab import ANSWER, exchange_check, measure, pair, send_frame


class FailoverTest(unittest.TestCase):
    def test_control(self):
        result = measure("healthy")
        self.assertEqual((result.signal, result.server), ("answer", "primary"))

    def test_silence_costs_the_read_timeout(self):
        result = measure("silent", timeout=0.15)
        self.assertEqual((result.signal, result.server), ("timeout", "backup"))
        self.assertGreaterEqual(result.elapsed_ms, 140)

    def test_closed_connection_triggers_fallback(self):
        result = measure("stop")
        self.assertEqual((result.signal, result.server), ("EOF", "backup"))

    def test_wrong_address_is_rejected(self):
        with ExitStack() as stack:
            client, server = pair(stack)
            send_frame(server, ANSWER[:-1] + b"\x08")
            with self.assertRaises(ValueError):
                exchange_check(client, ANSWER)


if __name__ == "__main__":
    unittest.main()
