"""Optional MCP stdio server with four zero-argument, synthetic read tools."""
from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations

from decisions import query


server = FastMCP("offline-monitor", log_level="WARNING")
read_only = ToolAnnotations(readOnlyHint=True, openWorldHint=False)
snapshot = {"ready": True, "last_check": "2026-01-10T10:00:00Z",
            "samples": [1, 0, 1], "summary": "2 of 3 ready", "internal": "fixture"}


@server.tool(annotations=read_only)
def status() -> dict[str, bool]:
    """Return the last readiness value."""
    return query("operator", "status", snapshot)


@server.tool(annotations=read_only)
def diagnostics() -> dict[str, str]:
    """Return the last observation time."""
    return query("operator", "diagnostics", snapshot)


@server.tool(annotations=read_only)
def history() -> dict[str, list[int]]:
    """Return the sample series."""
    return query("operator", "history", snapshot)


@server.tool(annotations=read_only)
def report() -> dict[str, str]:
    """Return the summary."""
    return query("operator", "report", snapshot)


if __name__ == "__main__":
    server.run(transport="stdio")
