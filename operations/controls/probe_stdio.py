"""Optional integration test. Start a child process using the same interpreter."""
import asyncio
from pathlib import Path
import sys
import unittest

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


class StdioProbe(unittest.IsolatedAsyncioTestCase):
    async def test_real_stdio_session(self):
        parameters = StdioServerParameters(
            command=sys.executable,
            args=["-B", str(Path(__file__).with_name("mcp_probe.py").resolve())],
        )
        expected = {"status": {"ready": True},
                    "diagnostics": {"last_check": "2026-01-10T10:00:00Z"},
                    "history": {"samples": [1, 0, 1]},
                    "report": {"summary": "2 of 3 ready"}}
        async with asyncio.timeout(30), stdio_client(parameters) as (reader, writer):
            async with ClientSession(reader, writer) as session:
                info = await session.initialize()
                self.assertEqual(info.serverInfo.name, "offline-monitor")
                tools = (await session.list_tools()).tools
                self.assertCountEqual([tool.name for tool in tools], expected)
                for tool in tools:
                    self.assertTrue(tool.annotations.readOnlyHint)
                    self.assertEqual(tool.inputSchema["properties"], {})
                    response = await session.call_tool(tool.name, {})
                    self.assertFalse(response.isError)
                    self.assertEqual(response.structuredContent, expected[tool.name])
                denied = await session.call_tool("write", {})
                self.assertTrue(denied.isError)


if __name__ == "__main__":
    unittest.main(verbosity=2)
